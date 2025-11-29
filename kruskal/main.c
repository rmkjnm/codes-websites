#include <stdio.h>
#include <stdlib.h>

// Structure to represent an edge between two cities
typedef struct {
    int src, dest, weight;
} Edge;

// Structure to represent a subset for union-find
typedef struct {
    int parent, rank;
} Subset;

int num_nodes, num_edges;
Edge edges[100];  // Edge list (you can adjust the size as per your input)

// Function prototypes
int find(Subset subsets[], int i);
void unionSets(Subset subsets[], int x, int y);
int compareEdges(const void* a, const void* b);
void kruskalMST();

// Function to find the root of a node in the union-find structure
int find(Subset subsets[], int i) {
    if (subsets[i].parent != i)
        subsets[i].parent = find(subsets, subsets[i].parent);
    return subsets[i].parent;
}

// Function to perform the union of two sets
void unionSets(Subset subsets[], int x, int y) {
    int rootX = find(subsets, x);
    int rootY = find(subsets, y);

    // Union by rank
    if (subsets[rootX].rank < subsets[rootY].rank)
        subsets[rootX].parent = rootY;
    else if (subsets[rootX].rank > subsets[rootY].rank)
        subsets[rootY].parent = rootX;
    else {
        subsets[rootY].parent = rootX;
        subsets[rootX].rank++;
    }
}

// Function to compare two edges based on their weight (used for sorting edges)
int compareEdges(const void* a, const void* b) {
    Edge* edgeA = (Edge*)a;
    Edge* edgeB = (Edge*)b;
    return edgeA->weight - edgeB->weight;
}

// Kruskal's algorithm to find the Minimum Spanning Tree (MST)
void kruskalMST() {
    Edge result[num_nodes];  // To store the edges included in the MST
    int mst_cost = 0;        // Total cost of the MST
    int e = 0;               // Index for result[]
    int i = 0;               // Index for sorted edges

    // Step 1: Sort all the edges in non-decreasing order of their weight
    qsort(edges, num_edges, sizeof(Edge), compareEdges);

    // Create subset array for union-find
    Subset* subsets = (Subset*) malloc(num_nodes * sizeof(Subset));
    for (int v = 0; v < num_nodes; v++) {
        subsets[v].parent = v;
        subsets[v].rank = 0;
    }

    // Step 2: Pick the smallest edge and check if it forms a cycle
    while (e < num_nodes - 1 && i < num_edges) {
        Edge next_edge = edges[i++];

        int x = find(subsets, next_edge.src);
        int y = find(subsets, next_edge.dest);

        // If including this edge doesn't cause a cycle
        if (x != y) {
            result[e++] = next_edge;
            mst_cost += next_edge.weight;
            unionSets(subsets, x, y);
        }
    }

    // Print the results
    printf("Minimum cost: %d\n", mst_cost);
    printf("Connections to establish:\n");
    for (i = 0; i < e; i++)
        printf("%d-%d\n", result[i].src, result[i].dest);

    // Free the allocated memory for subsets
    free(subsets);
}

// Driver function
int main() {
    // Read input from input.txt
    FILE *input_file = fopen("input.txt", "r");
    if (input_file == NULL) {
        printf("Error: Unable to open input file.\n");
        return 1;
    }

    // Read number of nodes and edges
    fscanf(input_file, "%d %d", &num_nodes, &num_edges);

    // Read edges
    for (int i = 0; i < num_edges; i++) {
        fscanf(input_file, "%d %d %d", &edges[i].src, &edges[i].dest, &edges[i].weight);
    }

    // Close the input file
    fclose(input_file);

    // Run Kruskal's algorithm to find the MST
    kruskalMST();

    return 0;
}
