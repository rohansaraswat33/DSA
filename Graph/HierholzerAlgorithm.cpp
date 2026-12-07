
/*
    EULERIAN PATH - HIERHOLZER'S ALGORITHM (DIRECTED GRAPH)

    ==================== IMPORTANT POINTS ====================

    1. EULERIAN PATH:
       - Visits every edge exactly once.
       - Vertices can be visited multiple times.
       - Starting vertex and ending vertex can be different.

    2. EULERIAN GRAPH (EULERIAN CIRCUIT):
       - A graph containing a closed trail that visits every
         edge exactly once.
       - Starting vertex = Ending vertex.
       - Every vertex has indegree = outdegree.
       - Can start from any vertex with outgoing edges.

    3. SEMI-EULERIAN GRAPH (EULERIAN PATH):
       - A graph containing an open trail that visits every
         edge exactly once.
       - Starting vertex != Ending vertex.
       - Exactly one vertex: outdegree = indegree + 1 (START).
       - Exactly one vertex: indegree = outdegree + 1 (END).
       - All other vertices: indegree = outdegree.

    4. EULERIAN PATH CONDITIONS:
       - Exactly one START vertex (outdegree - indegree = 1).
       - Exactly one END vertex (indegree - outdegree = 1).
       - All other vertices have indegree = outdegree.
       - For an Eulerian Circuit, all vertices have
         indegree = outdegree.
       - Circuit is also a valid Eulerian Path.

    5. CONNECTIVITY:
       - All non-isolated vertices must be connected
         when edge directions are ignored.
       - Isolated vertices do not affect the result.

    6. HIERHOLZER'S ALGORITHM:
       - Start from the appropriate starting vertex.
       - Traverse unused edges using a stack.
       - If no unused outgoing edge exists:
           * Add the vertex to the path.
           * Pop it from the stack.
       - Reverse the path after traversal.

    7. STARTING NODE SELECTION:
       - Semi-Eulerian: Start at vertex with
         outdegree - indegree = 1.
       - Eulerian Circuit: Start at any vertex with
         outgoing edges.

    8. VALIDATION:
       - Path must contain E + 1 vertices.
       - Degree conditions must also be satisfied.
       - All edges must be visited exactly once.
       - Path size validation catches disconnected edge
         components that cannot be traversed in one path.

    9. IMPLEMENTATION DETAILS:
       - Use an adjacency list for graph representation.
       - Use a stack for iterative DFS.
       - Remove edges after visiting to avoid revisiting.
       - Add vertices to the result during backtracking.
       - Reverse the result because vertices are added
         in reverse traversal order.

    10. COMPLEXITY:
        - Time: O(V + E)
        - Space: O(V + E)

*/

class Solution
{
private:
    vector<vector<int>> adj;
    vector<int> in, out;

    // Step 1: Build adjacency list and calculate degrees
    void buildGraph(int n, vector<vector<int>> &edges)
    {
        adj.assign(n, {});
        in.assign(n, 0);
        out.assign(n, 0);

        for (auto &edge : edges)
        {
            int u = edge[0];
            int v = edge[1];

            adj[u].push_back(v);
            out[u]++;
            in[v]++;
        }
    }

    // Step 2: Check Eulerian Path degree conditions
    bool isEulerian(int n)
    {
        int startCount = 0;
        int endCount = 0;

        for (int i = 0; i < n; i++)
        {
            int diff = out[i] - in[i];

            if (diff == 1)
            {
                startCount++;
            }
            else if (diff == -1)
            {
                endCount++;
            }
            else if (diff != 0)
            {
                return false;
            }
        }

        return (startCount == 1 && endCount == 1) ||
               (startCount == 0 && endCount == 0);
    }

    // Step 3: Find starting vertex
    int findStartNode(int n)
    {
        // Eulerian Path: start at vertex with out-in = 1
        for (int i = 0; i < n; i++)
        {
            if (out[i] - in[i] == 1)
            {
                return i;
            }
        }

        // Eulerian Circuit: any vertex with outgoing edges
        for (int i = 0; i < n; i++)
        {
            if (out[i] > 0)
            {
                return i;
            }
        }

        return -1;
    }

    // Step 4: Construct Eulerian Path using Hierholzer's Algorithm
    vector<int> constructPath(int start)
    {
        vector<int> path;
        stack<int> st;

        st.push(start);

        while (!st.empty())
        {
            int node = st.top();

            if (!adj[node].empty())
            {
                int next = adj[node].back();
                adj[node].pop_back();

                st.push(next);
            }
            else
            {
                path.push_back(node);
                st.pop();
            }
        }

        reverse(path.begin(), path.end());

        return path;
    }

public:
    vector<int> findEulerianPath(int n, vector<vector<int>> &edges)
    {
        // Step 1: Build graph
        buildGraph(n, edges);

        // Step 2: Validate degree conditions
        if (!isEulerian(n))
        {
            return {};
        }

        // Step 3: Find starting node
        int start = findStartNode(n);

        if (start == -1)
        {
            return {};
        }

        // Step 4: Construct path
        vector<int> path = constructPath(start);

        // Step 5: Validate all edges were visited
        if (path.size() != edges.size() + 1)
        {
            return {};
        }

        return path;
    }
};
