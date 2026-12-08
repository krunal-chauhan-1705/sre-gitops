# The remediation-agent's sandbox: sandboxd (agent-sandbox's in-pod runtime the Deep Agents
# backend talks to) + the tools to change and check app code and Helm charts.
# Built locally: scripts/build-image.sh sre-sandbox
FROM registry.k8s.io/agent-sandbox/sandboxd:v1.0.13 AS sandboxd

FROM python:3.12-slim AS tools
ARG TARGETARCH
# Helm = the agent's validate_fix version; kubectl = the cluster's Kubernetes minor
ARG HELM_VERSION=v3.14.0
ARG KUBECTL_VERSION=v1.30.14
ARG KUBECONFORM_VERSION=v0.7.0
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
 && curl -fsSL https://get.helm.sh/helm-${HELM_VERSION}-linux-${TARGETARCH}.tar.gz | tar xz -C /tmp \
 && curl -fsSLo /tmp/kubectl https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${TARGETARCH}/kubectl \
 && curl -fsSL https://github.com/yannh/kubeconform/releases/download/${KUBECONFORM_VERSION}/kubeconform-linux-${TARGETARCH}.tar.gz | tar xz -C /tmp

FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir pytest==8.3.4 \
 && useradd -u 1000 -m -d /home/sandbox sandbox
COPY --from=sandboxd /usr/local/bin/sandboxd /usr/local/bin/sandboxd
COPY --from=tools /tmp/linux-*/helm /tmp/kubeconform /usr/local/bin/
COPY --from=tools --chmod=0755 /tmp/kubectl /usr/local/bin/kubectl
# /app is the writable workspace (an emptyDir in the SandboxTemplate); HOME lives there too
ENV HOME=/app PIP_USER=1 PATH=/app/.local/bin:$PATH
USER 1000
WORKDIR /app
ENTRYPOINT ["/usr/local/bin/sandboxd", "--root-dir=/app", "--rest-port=8080", "--grpc-port=9090"]
