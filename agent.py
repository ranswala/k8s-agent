"""
Multi-Tool DevOps Agent — Kubernetes issues.
Run from the repository root: python3 agent.py
"""

import subprocess
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain.agents import create_agent as create_react_agent


# --- Kubernetes tools ---

@tool
def list_pods(namespace: str = "default") -> str:
    """List all pods in a Kubernetes namespace with their status."""
    result = subprocess.run(
        ["kubectl", "get", "pods", "-n", namespace],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


@tool
def describe_pod(pod_name: str, namespace: str = "default") -> str:
    """Get detailed info about a Kubernetes pod including events and conditions."""
    result = subprocess.run(
        ["kubectl", "describe", "pod", pod_name, "-n", namespace],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


@tool
def get_events(namespace: str = "default") -> str:
    """Get recent Kubernetes events in a namespace (useful for troubleshooting)."""
    result = subprocess.run(
        ["kubectl", "get", "events", "-n", namespace, "--sort-by=.lastTimestamp"],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


@tool
def get_pod_logs(
    pod_name: str,
    namespace: str = "default",
    container: str = "",
    tail: int = 100,
) -> str:
    """Get recent logs from a Kubernetes pod, optionally for one container."""
    command = [
        "kubectl", "logs", pod_name, "-n", namespace,
        "--tail", str(tail),
    ]
    if container:
        command.extend(["-c", container])
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout or result.stderr


@tool
def get_pod_yaml(pod_name: str, namespace: str = "default") -> str:
    """Get the full YAML definition for a Kubernetes pod."""
    result = subprocess.run(
        ["kubectl", "get", "pod", pod_name, "-n", namespace, "-o", "yaml"],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


@tool
def get_nodes() -> str:
    """List Kubernetes nodes with status, roles, version, addresses, and runtime."""
    result = subprocess.run(
        ["kubectl", "get", "nodes", "-o", "wide"],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


@tool
def describe_node(node_name: str) -> str:
    """Get detailed Kubernetes node status, capacity, conditions, and events."""
    result = subprocess.run(
        ["kubectl", "describe", "node", node_name],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


@tool
def get_namespaces() -> str:
    """List Kubernetes namespaces and their status."""
    result = subprocess.run(
        ["kubectl", "get", "namespaces"],
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr


llm = ChatOllama(model="gemma4", temperature=0)
tools = [
    list_pods,
    describe_pod,
    get_events,
    get_pod_logs,
    get_pod_yaml,
    get_nodes,
    describe_node,
    get_namespaces,
]
agent = create_react_agent(llm, tools)

print("\nMulti-Tool DevOps Agent")
print("-" * 40)
print("I can troubleshoot Kubernetes issues.")
print("Type 'quit' to exit.\n")

while True:
    question = input("> ").strip()
    if question.lower() in ("quit", "exit", "q"):
        break
    if not question:
        continue

    print("\nThinking...\n")
    result = agent.invoke({"messages": [("user", question)]})
    print(result["messages"][-1].content)
    print()