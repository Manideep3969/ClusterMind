#!/bin/bash
set -e

echo "=== K8s Agent Watch - Kind Cluster Setup ==="

if ! command -v kind &> /dev/null; then
    echo "Error: kind is not installed."
    echo "Install it with: brew install kind"
    exit 1
fi

if ! command -v kubectl &> /dev/null; then
    echo "Error: kubectl is not installed."
    echo "Install it with: brew install kubectl"
    exit 1
fi

CLUSTER_NAME="k8s-agent-watch"

echo "Creating Kind cluster '$CLUSTER_NAME'..."
if kind get clusters | grep -q "$CLUSTER_NAME"; then
    echo "Cluster '$CLUSTER_NAME' already exists. Deleting and recreating..."
    kind delete cluster --name "$CLUSTER_NAME"
fi

kind create cluster --name "$CLUSTER_NAME" --config - <<EOF
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: worker
- role: worker
EOF

echo "Setting kubectl context..."
kubectl config use-context "kind-$CLUSTER_NAME"

echo "Installing metrics-server..."
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl patch deployment metrics-server -n kube-system --type='json' -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'

echo "Waiting for nodes to be ready..."
kubectl wait --for=condition=Ready nodes --all --timeout=120s

echo "Waiting for metrics-server to be ready..."
kubectl wait --for=condition=Available deployment/metrics-server -n kube-system --timeout=120s 2>/dev/null || echo "Metrics server may take a moment to stabilize"

echo ""
echo "=== Cluster '$CLUSTER_NAME' is ready! ==="
echo ""
echo "Nodes:"
kubectl get nodes
echo ""
echo "Deploy sample workloads with:"
echo "  kubectl apply -f k8s-manifests/"
echo ""
echo "Then start the backend:"
echo "  cd backend && uvicorn api.main:app --reload --port 8000"