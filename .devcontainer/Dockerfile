FROM python:3.14.10-bookworm@sha256:13a57226943464d23f343a209504f1c2771d497f23b3306c3eda85ec214ac9ca

ARG TRIVY_VERSION=0.77.0
RUN set -eu; \
    case "$(dpkg --print-architecture)" in \
      amd64) asset=64bit; sha=c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6 ;; \
      arm64) asset=ARM64; sha=fd74c0251b136a68532f1cdbe38c3a52c2da1b4f11b0b81f643babfbc36ca595 ;; \
      *) echo "Unsupported architecture for this lab" >&2; exit 1 ;; \
    esac; \
    curl -fsSL --retry 3 "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_Linux-${asset}.tar.gz" -o /tmp/trivy.tar.gz; \
    printf '%s  %s\n' "$sha" /tmp/trivy.tar.gz | sha256sum -c -; \
    tar xzf /tmp/trivy.tar.gz -C /usr/local/bin trivy; \
    rm /tmp/trivy.tar.gz
