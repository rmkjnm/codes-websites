# server.py
import grpc
from concurrent import futures
import time
import uuid
import threading
from google.protobuf.timestamp_pb2 import Timestamp

import banking_pb2
import banking_pb2_grpc



#   In-Memory Thread-Safe DataStore

class DataStore:
    def __init__(self):
        self._lock = threading.RLock()

        # Pre-loaded test accounts
        self.accounts = {
            'Manoj': 1000.0,
            'Pooja': 500.0,
            'Talia': 0.0,
        }

        # Transaction records
        self.transactions = []

    def get_balance(self, user_id):
        with self._lock:
            return float(self.accounts[user_id]) if user_id in self.accounts else None

    def set_balance(self, user_id, new_balance):
        with self._lock:
            if user_id not in self.accounts:
                return False
            self.accounts[user_id] = float(new_balance)
            return True

    def user_exists(self, user_id):
        with self._lock:
            return user_id in self.accounts

    def add_transaction(self, tx):
        with self._lock:
            self.transactions.append(tx)

    def get_transactions_for(self, user_id, limit=0):
        with self._lock:
            filtered = [
                tx for tx in self.transactions
                if tx['from'] == user_id or tx['to'] == user_id
            ]
            filtered.sort(key=lambda x: x['timestamp_seconds'], reverse=True)

            if limit and limit > 0:
                return filtered[:limit]

            return filtered


STORE = DataStore()

#   Account Management Service

class AccountManagementServicer(banking_pb2_grpc.AccountManagementServicer):

    def GetBalance(self, request, context):
        balance = STORE.get_balance(request.user_id)

        if balance is None:
            context.abort(grpc.StatusCode.NOT_FOUND,
                          f"User '{request.user_id}' not found")

        return banking_pb2.BalanceResponse(
            user_id=request.user_id,
            balance=balance
        )

    def UpdateBalance(self, request, context):
        if not STORE.user_exists(request.user_id):
            context.abort(grpc.StatusCode.NOT_FOUND,
                          f"User '{request.user_id}' not found")

        STORE.set_balance(request.user_id, request.new_balance)

        return banking_pb2.UpdateBalanceResponse(
            user_id=request.user_id,
            balance=request.new_balance
        )



#   Transaction Service

class TransactionServiceServicer(banking_pb2_grpc.TransactionServiceServicer):

    def InitiateTransfer(self, request, context):
        from_user = request.from_user_id
        to_user = request.to_user_id
        amount = float(request.amount)
        memo = request.memo or ""

        if amount <= 0:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT,
                          "Transfer amount must be > 0")

        with STORE._lock:
            if not STORE.user_exists(from_user):
                context.abort(grpc.StatusCode.NOT_FOUND, f"User '{from_user}' not found")

            if not STORE.user_exists(to_user):
                context.abort(grpc.StatusCode.NOT_FOUND, f"User '{to_user}' not found")

            from_balance = STORE.get_balance(from_user)
            to_balance = STORE.get_balance(to_user)

            if from_balance < amount:
                context.abort(grpc.StatusCode.FAILED_PRECONDITION, "Insufficient funds")

            # Perform transfer
            STORE.accounts[from_user] = from_balance - amount
            STORE.accounts[to_user] = to_balance + amount

            # Record transaction
            tx_id = str(uuid.uuid4())
            now = int(time.time())

            tx_record = {
                'transaction_id': tx_id,
                'from': from_user,
                'to': to_user,
                'amount': amount,
                'memo': memo,
                'timestamp_seconds': now,
            }

            STORE.add_transaction(tx_record)

        return banking_pb2.TransferResponse(
            transaction_id=tx_id,
            success=True,
            message="OK"
        )

    def GetTransactionHistory(self, request, context):
        user = request.user_id

        if not STORE.user_exists(user):
            context.abort(grpc.StatusCode.NOT_FOUND,
                          f"User '{user}' not found")

        history = STORE.get_transactions_for(user, request.limit)

        response = banking_pb2.TransactionHistoryResponse()

        for h in history:
            ts = Timestamp()
            ts.FromSeconds(h['timestamp_seconds'])

            response.transactions.add(
                transaction_id=h['transaction_id'],
                from_user_id=h['from'],
                to_user_id=h['to'],
                amount=h['amount'],
                memo=h['memo'],
                timestamp=ts
            )

        return response



#   gRPC Server Setup

def serve(port=50051):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    banking_pb2_grpc.add_AccountManagementServicer_to_server(
        AccountManagementServicer(), server
    )

    banking_pb2_grpc.add_TransactionServiceServicer_to_server(
        TransactionServiceServicer(), server
    )

    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"Server started on port {port}.")

    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        print("Shutting down...")
        server.stop(0)


if __name__ == "__main__":
    serve(50051)
