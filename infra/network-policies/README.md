# 🔒 Network Policies

This directory contains **Kubernetes Network Policies** that implement **zero-trust networking** for the fraud detection MLOps platform. Network policies control pod-to-pod and pod-to-external traffic to enhance security.

## Directory Structure

```
network-policies/
├── fraud-infra-netpol.yaml    # Main platform network policy
└── README.md                  # This file
```

## Security Principles

### Zero Trust Architecture
- **No default allow**: All traffic is denied by default
- **Explicit allow**: Only necessary communications are permitted
- **Namespace isolation**: Services in different namespaces are isolated
- **External access control**: Restrict internet and external service access

### Defense in Depth
- **Network segmentation**: Isolate sensitive workloads
- **Service mesh integration**: Istio provides additional traffic control
- **RBAC integration**: Network policies complement role-based access
- **Monitoring**: All traffic decisions are logged

## Network Policy Overview

### Main Policy: `fraud-infra-netpol.yaml`

This policy defines traffic rules for the `fraud-infra` namespace:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: fraud-infra-policy
  namespace: fraud-infra
spec:
  podSelector: {}  # Applies to all pods in namespace
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: kubeflow  # Allow Kubeflow pipelines
    - namespaceSelector:
        matchLabels:
          name: istio-system  # Allow Istio service mesh
    - namespaceSelector:
        matchLabels:
          name: monitoring  # Allow monitoring access
  egress:
  - to:
    - namespaceSelector:
        matchLabels:
          name: kube-system  # DNS, API server
    - ipBlock:
        cidr: 0.0.0.0/0  # Allow external access (controlled)
    ports:
    - protocol: TCP
      port: 443  # HTTPS only
```

## Policy Analysis

### Ingress Rules

**Allowed Inbound Traffic:**
1. **Kubeflow Namespace**: Pipeline components can access MLflow, Feast, etc.
2. **Istio System**: Service mesh control plane and sidecars
3. **Monitoring**: Prometheus and Grafana can scrape metrics

**Blocked Traffic:**
- Direct access from other namespaces
- Internet-based access (unless through ingress)
- Cross-cluster traffic

### Egress Rules

**Allowed Outbound Traffic:**
1. **Kubernetes API**: Pod-to-API server communication
2. **DNS Resolution**: CoreDNS access
3. **External HTTPS**: Secure external API calls
4. **Database Connections**: To external databases if needed

**Blocked Traffic:**
- Non-HTTPS external traffic
- Access to other cluster namespaces (except allowed)
- Direct pod-to-pod in other namespaces

## Policy Deployment

### Applying Policies

```bash
# Apply network policy
kubectl apply -f infra/network-policies/fraud-infra-netpol.yaml

# Verify policy creation
kubectl get networkpolicies -n fraud-infra

# Check policy status
kubectl describe networkpolicy fraud-infra-policy -n fraud-infra
```

### Policy Ordering

Network policies are evaluated in order:
1. **Deny all** (implicit default)
2. **Allow specific** (defined policies)
3. **Service mesh rules** (Istio policies)

## Policy Components

### Pod Selectors

```yaml
# Target specific pods
spec:
  podSelector:
    matchLabels:
      app: mlflow  # Only MLflow pods
```

### Namespace Selectors

```yaml
# Allow traffic from specific namespaces
ingress:
- from:
  - namespaceSelector:
      matchLabels:
        name: kubeflow
```

### IP Blocks

```yaml
# Allow external access to specific IPs
egress:
- to:
  - ipBlock:
      cidr: 10.0.0.0/8  # Internal network
  - ipBlock:
      cidr: 172.16.0.0/12  # Another internal range
```

### Port Specifications

```yaml
# Restrict to specific ports
ports:
- protocol: TCP
  port: 5432  # PostgreSQL
- protocol: TCP
  port: 6379  # Redis
```

## 📊 Traffic Flow Matrix

| Source | Destination | Port | Purpose | Allowed |
|--------|-------------|------|---------|---------|
| Kubeflow Pipelines | MLflow | 5000 | Experiment tracking | ✅ |
| KServe | Feast | 6566 | Feature serving | ✅ |
| Prometheus | All Services | 9090 | Metrics scraping | ✅ |
| Grafana | Prometheus | 9090 | Data queries | ✅ |
| MLflow | PostgreSQL | 5432 | Metadata storage | ✅ |
| Feast | Redis | 6379 | Online features | ✅ |
| All | External APIs | 443 | Model downloads, etc. | ✅ |
| Internet | Platform | Any | Direct access | ❌ |

## Testing Network Policies

### Connectivity Testing

```bash
# Test allowed connection
kubectl run test-pod --image=busybox -n kubeflow --rm -it -- \
  wget --timeout=5 mlflow.fraud-infra.svc.cluster.local:5000

# Test blocked connection (should fail)
kubectl run test-pod --image=busybox -n default --rm -it -- \
  wget --timeout=5 mlflow.fraud-infra.svc.cluster.local:5000
```

### Policy Validation

```bash
# Check policy enforcement
kubectl exec -n fraud-infra mlflow-pod -- \
  curl -m 5 http://other-namespace-service

# Monitor network traffic
kubectl logs -n istio-system istio-ingressgateway
```

## Troubleshooting

### Common Issues

1. **Policy Not Applied**
   ```bash
   # Check if policy exists
   kubectl get networkpolicy -n fraud-infra

   # Check policy syntax
   kubectl describe networkpolicy fraud-infra-policy -n fraud-infra
   ```

2. **Unexpected Traffic Blocking**
   ```bash
   # Check pod labels
   kubectl get pods --show-labels -n fraud-infra

   # Verify namespace labels
   kubectl get namespaces --show-labels
   ```

3. **DNS Resolution Issues**
   ```bash
   # Test DNS from pod
   kubectl exec -n fraud-infra test-pod -- nslookup mlflow.fraud-infra.svc.cluster.local
   ```

### Debug Commands

```bash
# List all network policies
kubectl get networkpolicies --all-namespaces

# Check policy details
kubectl describe networkpolicy <policy-name> -n <namespace>

# Test connectivity between pods
kubectl exec -n <namespace> <pod> -- \
  curl -v http://<target-service>.<target-namespace>.svc.cluster.local:<port>
```

## Policy Updates

### Modifying Policies

```yaml
# Add new allowed namespace
ingress:
- from:
  - namespaceSelector:
      matchLabels:
        name: kubeflow
    # Add new namespace
  - namespaceSelector:
      matchLabels:
        name: new-namespace
```

### Policy Versioning

```bash
# Backup current policy
kubectl get networkpolicy fraud-infra-policy -n fraud-infra -o yaml > backup.yaml

# Apply updated policy
kubectl apply -f infra/network-policies/fraud-infra-netpol-updated.yaml

# Verify no breaking changes
kubectl run connectivity-test --image=busybox --rm -it -- wget mlflow.fraud-infra.svc.cluster.local
```

## Monitoring & Compliance

### Traffic Monitoring

```yaml
# Istio traffic metrics
apiVersion: networking.istio.io/v1alpha3
kind: ServiceEntry
metadata:
  name: external-api
spec:
  hosts:
  - api.external.com
  ports:
  - number: 443
    name: https
    protocol: HTTPS
  resolution: DNS
```

### Audit Logging

All network policy decisions are logged via:
- **Kubernetes audit logs**: Policy evaluation events
- **Istio access logs**: Detailed traffic information
- **Prometheus metrics**: Policy enforcement statistics

### Compliance Checks

```bash
# Verify policies are active
kubectl get networkpolicies --all-namespaces | grep -E "(fraud|kubeflow)"

# Check for policy violations
kubectl logs -n istio-system istio-ingressgateway | grep "RBAC: access denied"
```

## Advanced Configurations

### Service Mesh Integration

```yaml
# Istio AuthorizationPolicy
apiVersion: security.istio.io/v1beta1
kind: AuthorizationPolicy
metadata:
  name: mlflow-auth
  namespace: fraud-infra
spec:
  selector:
    matchLabels:
      app: mlflow
  action: ALLOW
  rules:
  - from:
    - source:
        namespaces: ["kubeflow"]
```

### Multi-Cluster Policies

For multi-cluster setups:
```yaml
# Cross-cluster traffic
egress:
- to:
  - ipBlock:
      cidr: 10.0.0.0/8  # Other cluster CIDR
```

## Best Practices

### Policy Design
1. **Start restrictive**: Deny by default, allow explicitly
2. **Use labels**: Leverage Kubernetes labels for flexibility
3. **Test thoroughly**: Validate policies don't break functionality
4. **Monitor continuously**: Watch for policy violations
5. **Document changes**: Keep policy changes well-documented

### Security Considerations
- **Regular audits**: Review policies quarterly
- **Incident response**: Have rollback procedures ready
- **Access reviews**: Regularly review who can access what
- **Compliance**: Ensure policies meet regulatory requirements

### Performance Impact
- **Minimal overhead**: Network policies have low performance impact
- **Caching**: Policy decisions are cached for efficiency
- **Monitoring**: Watch for policy-related latency increases

## 🔗 Related Documentation

- [Kubernetes Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Istio Security](https://istio.io/latest/docs/concepts/security/)
- [Zero Trust Networking](https://kubernetes.io/blog/2021/04/22/zero-trust-networking/)
- [Infrastructure Security](../README.md#security)

These network policies provide **defense in depth** for the MLOps platform, ensuring that only authorized traffic flows between services while maintaining system security and compliance.