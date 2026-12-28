"""The two servers that are compared, and the only cluster they may talk to."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUST=ROOT+"/target/rust/nauvi"; OURS=os.path.abspath(os.environ.get("OURS",ROOT+"/target/nauvi")); KUBE=ROOT+"/.100x/kind.kubeconfig"
