# Secrets Management

This directory contains **Kubernetes Secrets** for managing sensitive configuration data in the fraud detection MLOps platform. Secrets store encrypted credentials, API keys, and other sensitive information.

## Directory Structure

```
secrets/
├── secrets.yaml          # Main secrets manifest
└── README.md            # This file
```

## Security Principles

### Secret Management Best Practices
- **Encryption at rest**: All secrets are encrypted in etcd
- **Access control**: RBAC limits who can read secrets
- **No plain text**: Never store secrets in code or config files
- **Rotation**: Regular secret rotation policies
- **Auditing**: All secret access is logged

### Encryption Strategy
- **AES-256-GCM**: Kubernetes default encryption
- **Envelope encryption**: Additional layer with KMS if needed
- **TLS in transit**: All secret transmission is encrypted
- **Secure mounting**: Secrets mounted as files or environment variables

## Secrets Overview

### Main Secrets File: `secrets.yaml`

Contains encrypted secrets for all platform services:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: fraud-platform-secrets
  namespace: fraud-infra
type: Opaque
data:
  # Database credentials
  postgresql-password: <base64-encoded>
  postgresql-username: <base64-encoded>

  # Object storage
  minio-access-key: <base64-encoded>
  minio-secret-key: <base64-encoded>

  # Redis
  redis-password: <base64-encoded>

  # MLflow
  mlflow-tracking-username: <base64-encoded>
  mlflow-tracking-password: <base64-encoded>

  # External APIs (if any)
  api-key-external: <base64-encoded>
```

## Secret Types

### Opaque Secrets
General-purpose secrets for key-value pairs:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: database-secret
type: Opaque
data:
  password: cGFzc3dvcmQ=  # base64 encoded
  username: dXNlcg==     # base64 encoded
```

### TLS Secrets
For SSL/TLS certificates:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: tls-secret
type: kubernetes.io/tls
data:
  tls.crt: <base64-encoded-cert>
  tls.key: <base64-encoded-key>
```

### Service Account Tokens
For Kubernetes API access:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: service-account-token
type: kubernetes.io/service-account-token
```

## Secret Deployment

### Creating Secrets

```bash
# Apply secrets manifest
kubectl apply -f infra/secrets/secrets.yaml

# Verify secret creation
kubectl get secrets -n fraud-infra

# Check secret contents (keys only)
kubectl describe secret fraud-platform-secrets -n fraud-infra
```

### From Command Line

```bash
# Create secret from literal values
kubectl create secret generic db-secret \
  --from-literal=username=mlflow \
  --from-literal=password=securepassword \
  -n fraud-infra

# Create from file
echo "securepassword" > password.txt
kubectl create secret generic db-secret \
  --from-file=password=password.txt \
  -n fraud-infra
```

### From Environment Variables

```bash
# Create from env file
echo "USERNAME=mlflow" > .env
echo "PASSWORD=securepassword" >> .env
kubectl create secret generic db-secret \
  --from-env-file=.env \
  -n fraud-infra
```

## Secret Usage

### Environment Variables

```yaml
# In deployment spec
env:
- name: POSTGRES_PASSWORD
  valueFrom:
    secretKeyRef:
      name: fraud-platform-secrets
      key: postgresql-password
```

### Volume Mounts

```yaml
# Mount secrets as files
volumes:
- name: secret-volume
  secret:
    secretName: fraud-platform-secrets
containers:
- name: app
  volumeMounts:
  - name: secret-volume
    mountPath: /etc/secrets
    readOnly: true
```

### ConfigMaps vs Secrets

| Aspect | ConfigMap | Secret |
|--------|-----------|--------|
| **Data Type** | Non-sensitive | Sensitive |
| **Encoding** | Plain text | Base64 |
| **Storage** | etcd | etcd (encrypted) |
| **Access** | Same as pods | RBAC controlled |
| **Use Case** | App config | Passwords, keys |

## Secret Categories

### Database Secrets
```yaml
# PostgreSQL credentials
postgresql-password: <encoded>
postgresql-username: mlflow

# Redis credentials
redis-password: <encoded>
```

### Storage Secrets
```yaml
# MinIO S3 credentials
minio-access-key: <encoded>
minio-secret-key: <encoded>

# Cloud storage (AWS S3, GCS)
aws-access-key-id: <encoded>
aws-secret-access-key: <encoded>
```

### Service Secrets
```yaml
# MLflow tracking server
mlflow-tracking-username: <encoded>
mlflow-tracking-password: <encoded>

# Feast feature store
feast-api-key: <encoded>
```

### External API Secrets
```yaml
# Third-party services
external-api-key: <encoded>
external-api-secret: <encoded>
```

## Secret Lifecycle

### Creation
1. **Generate secrets**: Use secure random generation
2. **Encode**: Base64 encode sensitive values
3. **Create manifest**: Add to `secrets.yaml`
4. **Apply**: Deploy to Kubernetes

### Rotation
1. **Generate new secrets**: Create new values
2. **Update manifest**: Replace old encoded values
3. **Rolling update**: Restart affected deployments
4. **Verify**: Ensure services work with new secrets
5. **Cleanup**: Remove old secret references

### Rotation Automation

```bash
# Script for secret rotation
#!/bin/bash
# Generate new password
NEW_PASSWORD=$(openssl rand -base64 32)

# Update secret
kubectl patch secret fraud-platform-secrets -n fraud-infra \
  --type='json' \
  -p="[{\"op\": \"replace\", \"path\": \"/data/postgresql-password\", \"value\": \"$(echo -n $NEW_PASSWORD | base64)\"}]"

# Restart affected deployments
kubectl rollout restart deployment mlflow -n fraud-infra
```

## Security Measures

### RBAC for Secrets

```yaml
# Role for secret access
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: secret-reader
  namespace: fraud-infra
rules:
- apiGroups: [""]
  resources: ["secrets"]
  verbs: ["get", "list", "watch"]
  resourceNames: ["fraud-platform-secrets"]
```

### Audit Logging

All secret access is audited:

```bash
# View audit logs
kubectl logs -n kube-system kube-apiserver | grep secret

# Check secret access events
kubectl get events -n fraud-infra | grep Secret
```

### Encryption Configuration

```yaml
# etcd encryption config
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources:
    - secrets
    providers:
    - aescbc:
        keys:
        - name: key1
          secret: <base64-encoded-key>
```

## Troubleshooting

### Common Issues

1. **Secret Not Found**
   ```bash
   # Check if secret exists
   kubectl get secret fraud-platform-secrets -n fraud-infra

   # Check namespace
   kubectl get secrets -n fraud-infra
   ```

2. **Decoding Issues**
   ```bash
   # Decode secret value
   kubectl get secret fraud-platform-secrets -o jsonpath='{.data.postgresql-password}' | base64 -d
   ```

3. **Permission Denied**
   ```bash
   # Check RBAC
   kubectl auth can-i get secret fraud-platform-secrets -n fraud-infra

   # Check service account
   kubectl get pods -o yaml | grep serviceAccount
   ```

### Debug Commands

```bash
# List all secrets
kubectl get secrets --all-namespaces

# Describe secret (shows keys only)
kubectl describe secret <secret-name> -n <namespace>

# Get secret YAML (shows encoded values)
kubectl get secret <secret-name> -n <namespace> -o yaml

# Check secret usage in pods
kubectl get pods -o jsonpath='{.items[*].spec.containers[*].envFrom[*].secretRef.name}' -n <namespace>
```

## Secret Management Tools

### External Secret Operator

For secrets from external providers:

```yaml
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: aws-secrets
spec:
  secretStoreRef:
    name: aws-store
    kind: SecretStore
  target:
    name: aws-secret
  data:
  - secretKey: password
    remoteRef:
      key: prod/database
      property: password
```

### Sealed Secrets

For GitOps-friendly secret management:

```yaml
apiVersion: bitnami.com/v1alpha1
kind: SealedSecret
metadata:
  name: fraud-secrets
spec:
  encryptedData:
    postgresql-password: <encrypted>
```

## Monitoring & Compliance

### Secret Usage Monitoring

```yaml
# Prometheus metrics for secret access
apiVersion: v1
kind: ConfigMap
metadata:
  name: secret-monitor
data:
  prometheus.yml: |
    scrape_configs:
    - job_name: 'kubernetes-secrets'
      kubernetes_sd_configs:
      - role: endpoints
      relabel_configs:
      - source_labels: [__meta_kubernetes_service_label_app]
        regex: secret-monitor
```

### Compliance Checks

- **Regular audits**: Review secret access logs
- **Access reviews**: Quarterly access entitlement reviews
- **Encryption validation**: Ensure secrets are properly encrypted
- **Rotation tracking**: Monitor secret age and rotation

## Best Practices

### Development
1. **Never commit secrets**: Use `.gitignore` for secret files
2. **Use different secrets**: Separate dev/staging/prod secrets
3. **Document secret usage**: Track which services use which secrets
4. **Test with fake secrets**: Use dummy values in development

### Production
1. **Automate rotation**: Implement automated secret rotation
2. **Monitor access**: Alert on unusual secret access patterns
3. **Backup secrets**: Include secrets in backup procedures
4. **Limit access**: Use principle of least privilege

### Security
1. **Strong passwords**: Use long, complex passwords
2. **Regular rotation**: Rotate secrets every 90 days
3. **Access logging**: Enable detailed audit logging
4. **Encryption**: Use additional encryption layers if needed

## 🔗 Related Documentation

- [Kubernetes Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)
- [RBAC Authorization](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [External Secrets Operator](https://external-secrets.io/)
- [Sealed Secrets](https://sealed-secrets.github.io/)

These secrets provide **secure storage and access** for all sensitive configuration in the MLOps platform, ensuring compliance with security best practices and regulatory requirements.