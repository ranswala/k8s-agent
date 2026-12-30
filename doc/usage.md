# Usage

## The Code

Two files:

1. **[`agent.py`](../agent.py)** — LangChain agent with 8 Kubernetes tools
2. **[`mcp_server.py`](../mcp_server.py)** — MCP server that exposes the Kubernetes tools to MCP-compatible clients such as Claude Desktop

Both files use `kubectl`, so they run commands against the Kubernetes cluster currently selected in your kubectl context.

### Available Kubernetes tools

- `list_pods` — list pods in a namespace
- `describe_pod` — inspect pod events, conditions, and container details
- `get_events` — list recent events in a namespace
- `get_pod_logs` — read recent pod logs, with optional container and line count
- `get_pod_yaml` — inspect the complete pod YAML
- `get_nodes` — list Kind or Kubernetes nodes
- `describe_node` — inspect node capacity, conditions, and events
- `get_namespaces` — list available namespaces

## Part 1: The Agent

### Step 1: Create a Kind cluster

```bash
kind create cluster --name k8s-agent
```

This should automatically switch your kubectl context. Verify:

```bash
kubectl cluster-info
```

```bash
kind export kubeconfig --name k8s-agent
```

### Step 2: Deploy a broken pod

From the repository root:

```bash
kubectl apply -f broken_pod.yaml
```

Wait 15 seconds, then check:

```bash
kubectl get pods
```

You should see `broken-pod` in `CrashLoopBackOff`. It starts, runs for 2 seconds, exits with code 1, and Kubernetes keeps restarting it.

### Step 3: Run the agent

Activate your virtual environment if it is not already active:

```bash
source .venv/bin/activate
```

Run the agent from the repository root:

```bash
python3 agent.py
```

Try prompts such as:

- `List the pods in the default namespace`
- `Describe the broken-pod`
- `Show me the recent events in the default namespace`
- `Show me the logs for the broken-pod`
- `Describe the Kind node`

Type `quit`, `exit`, or `q` to stop the agent.

### Clean up

```bash
kubectl delete -f broken_pod.yaml
```

### Try a healthy running pod

Create the healthy pod from the repository root:

```bash
kubectl create namespace dev --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f running_pod.yaml
```

Wait for it to become ready:

```bash
kubectl wait --for=condition=Ready pod/running-pod -n dev --timeout=60s
```

Check its status:

```bash
kubectl get pod running-pod -n dev
```

Run the agent again:

```bash
python3 agent.py
```

Ask the AI:

- `List the pods in the dev namespace`
- `Describe the running-pod in the dev namespace`
- `Show me the logs for the running-pod in the dev namespace`
- `Show me the latest 20 log lines for the running-pod in the dev namespace`

The `list_pods` tool shows the pod status, `describe_pod` shows conditions and container state, and `get_pod_logs` reads the timestamped heartbeat messages written by the pod.

Clean up the healthy pod:

```bash
kubectl delete -f running_pod.yaml
```

## Part 2: The MCP Server

### Step 1: Install FastMCP

FastMCP is already listed in `requirements.txt`, but you can install it separately if needed:

```bash
pip install fastmcp
```

### Step 2: Configure Claude Desktop

Install the claude desktop.
Open the Claude Desktop config file:

- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Linux:** `~/.config/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

Add this configuration:

```json
{
  "mcpServers": {
    "k8s-tools": {
      "command": "/absolute/path/to/k8s-agent/.venv/bin/python3",
      "args": [
        "/absolute/path/to/k8s-agent/mcp_server.py"
      ]
    }
  }
}
```

Get the repository path by running `pwd` in the repository root on macOS/Linux, or `cd` in the repository root on Windows. Append:

- macOS/Linux: `.venv/bin/python3` for the command
- macOS/Linux: `mcp_server.py` for the argument
- Windows: `.venv\Scripts\python.exe` for the command
- Windows: `mcp_server.py` for the argument

**Important:** The command must point to your virtual environment Python, not just `python3`. Claude Desktop uses the system Python by default, which may not have FastMCP or the other dependencies installed.

### Step 3: Restart Claude Desktop

Fully quit Claude Desktop (`Cmd+Q` on macOS, not just close the window) and reopen it. You should see a tools indicator showing 8 available tools.

### Step 4: Test it

Make sure the broken pod is still running, or redeploy it:

```bash
kubectl apply -f broken_pod.yaml
```

In Claude Desktop, ask:

- `List the pods in my cluster`
- `Describe the broken-pod`
- `Show me the events in the default namespace`
- `Show me the logs for the broken-pod`
- `List the nodes and describe the Kind node`

Claude Desktop calls your MCP server's tools to get the answers. The tools are the same as those used by `agent.py`, but the AI system is different.

### Clean up

```bash
kubectl delete -f broken_pod.yaml
kind delete cluster --name k8s-agent
```
