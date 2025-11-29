# client.py
import grpc
import banking_pb2
import banking_pb2_grpc

def safe_call(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except grpc.RpcError as e:
        print(f"RPC failed: {e.code()} - {e.details()}")
        return None

def run():
    channel = grpc.insecure_channel('localhost:50051')
    acct_stub = banking_pb2_grpc.AccountManagementStub(channel)
    tx_stub = banking_pb2_grpc.TransactionServiceStub(channel)

    print('=== Balances ===')
    for u in ['Manoj', 'Pooja', 'Talia']:
        r = safe_call(acct_stub.GetBalance, banking_pb2.BalanceRequest(user_id=u))
        if r:
            print(u, r.balance)

    print('\n=== Transfer Manoj -> Pooja 200 ===')
    tr = safe_call(tx_stub.InitiateTransfer, banking_pb2.TransferRequest(from_user_id='Manoj', to_user_id='Pooja', amount=200.0, memo='rent'))
    if tr:
        print('Transfer result:', tr.success, tr.transaction_id, tr.message)

    print('\n=== Balances after transfer ===')
    for u in ['Manoj', 'Pooja']:
        r = safe_call(acct_stub.GetBalance, banking_pb2.BalanceRequest(user_id=u))
        if r:
            print(u, r.balance)

    print('\n=== Transfer Talia -> Manoj 100 (should fail) ===')
    tr = safe_call(tx_stub.InitiateTransfer, banking_pb2.TransferRequest(from_user_id='Talia', to_user_id='Manoj', amount=100.0))

    print('\n=== Transaction history for Manoj ===')
    h = safe_call(tx_stub.GetTransactionHistory, banking_pb2.TransactionHistoryRequest(user_id='Manoj', limit=10))
    if h:
        for tx in h.transactions:
            print(tx.transaction_id, tx.from_user_id, '->', tx.to_user_id, tx.amount, tx.memo)

if __name__ == '__main__':
    run()
