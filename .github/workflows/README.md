# CI/CD Pipelines

This directory contains **GitHub Actions workflows** for continuous integration and continuous deployment of the fraud detection MLOps platform. The CI/CD pipelines ensure code quality, security, and automated deployment.

## Directory Structure

```
.github/
├── workflows/                # GitHub Actions workflows
│   ├── ci.yml               # Continuous Integration pipeline
│   └── cd.yml               # Continuous Deployment pipeline
└── README.md               # This file
```

## CI/CD Architecture

### Pipeline Overview

```
Code Push → CI Pipeline → Security Scan → Test → Build → CD Pipeline → Deploy
```

### CI Pipeline (`ci.yml`)
**Purpose**: Validate code quality and security before merge

**Triggers**:
- Pull requests to `main` branch
- Pushes to `main` branch
- Manual workflow dispatch

**Stages**:
1. **Code Quality**: Linting, formatting, type checking
2. **Security Scanning**: Vulnerability detection, secrets scanning
3. **Testing**: Unit tests, integration tests
4. **Build**: Docker image building and validation

### CD Pipeline (`cd.yml`)
**Purpose**: Deploy platform changes to staging/production

**Triggers**:
- Successful CI pipeline completion
- Manual deployment approval
- Scheduled deployments

**Stages**:
1. **Environment Setup**: Configure deployment environment
2. **Infrastructure Deployment**: Update Kubernetes resources
3. **Service Deployment**: Deploy application services
4. **Validation**: Post-deployment testing and monitoring

## CI Pipeline Configuration

### Workflow Triggers

```yaml
# ci.yml
name: CI

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]
  workflow_dispatch:

jobs:
  quality:
    # Code quality checks
  security:
    # Security scanning
  test:
    # Testing
  build:
    # Build validation
```

### Code Quality Job

```yaml
quality:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.8'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install flake8 black isort mypy

    - name: Lint with flake8
      run: flake8 pipelines/ models/ --count --select=E9,F63,F7,F82 --show-source --statistics

    - name: Format check with black
      run: black --check --diff pipelines/ models/

    - name: Import sorting check
      run: isort --check-only --diff pipelines/ models/

    - name: Type checking with mypy
      run: mypy pipelines/ models/ --ignore-missing-imports
```

### Security Scanning Job

```yaml
security:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v3

    - name: Run Trivy vulnerability scanner
      uses: aquasecurity/trivy-action@master
      with:
        scan-type: 'fs'
        scan-ref: '.'
        format: 'sarif'
        output: 'trivy-results.sarif'

    - name: Upload Trivy scan results
      uses: github/codeql-action/upload-sarif@v2
      if: always()
      with:
        sarif_file: 'trivy-results.sarif'

    - name: Check for secrets
      uses: gitleaks/gitleaks-action@v2
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

    - name: Security audit for Python dependencies
      run: |
        pip install safety
        safety check --full-report
```

### Testing Job

```yaml
test:
  runs-on: ubuntu-latest
  strategy:
    matrix:
      python-version: [3.8, 3.9, '3.10']

  steps:
    - uses: actions/checkout@v3

    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov

    - name: Run unit tests
      run: |
        pytest tests/ -v --cov=pipelines/ --cov=models/ --cov-report=xml

    - name: Upload coverage reports
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        flags: unittests
        name: codecov-umbrella
```

### Build Validation Job

```yaml
build:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v3

    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2

    - name: Build Docker images
      run: |
        # Build pipeline component images
        docker build -f pipelines/components/Dockerfile.ingest -t fraud/ingest:latest .
        docker build -f pipelines/components/Dockerfile.train -t fraud/train:latest .
        docker build -f pipelines/components/Dockerfile.evaluate -t fraud/evaluate:latest .

    - name: Validate Docker images
      run: |
        # Test image functionality
        docker run --rm fraud/ingest:latest python -c "import pandas; print('OK')"
        docker run --rm fraud/train:latest python -c "import sklearn; print('OK')"
```

## CD Pipeline Configuration

### Environment-Based Deployment

```yaml
# cd.yml
name: CD

on:
  workflow_run:
    workflows: ["CI"]
    branches: [main]
    types:
      - completed
  workflow_dispatch:
    inputs:
      environment:
        description: 'Deployment environment'
        required: true
        default: 'staging'
        type: choice
        options:
        - staging
        - production

jobs:
  deploy-staging:
    if: github.event_name == 'workflow_run' && github.event.workflow_run.conclusion == 'success'
    environment: staging
    # Staging deployment job

  deploy-production:
    if: github.event.inputs.environment == 'production'
    environment: production
    # Production deployment job
```

### Staging Deployment

```yaml
deploy-staging:
  runs-on: ubuntu-latest
  environment: staging
  steps:
    - uses: actions/checkout@v3

    - name: Configure kubectl
      uses: azure/k8s-set-context@v3
      with:
        method: kubeconfig
        kubeconfig: ${{ secrets.STAGING_KUBECONFIG }}

    - name: Deploy infrastructure
      run: |
        ./scripts/setup_phase1.sh
        ./scripts/deploy_phase1.sh
        ./scripts/setup_phase2.sh
        ./scripts/deploy_phase2.sh

    - name: Deploy application
      run: |
        ./scripts/deploy_phase3.sh  # MLflow
        ./scripts/deploy_phase4.sh  # Feast
        ./scripts/deploy_phase6.sh  # Pipelines

    - name: Run integration tests
      run: |
        # Test service endpoints
        curl -f http://mlflow.fraud-staging.svc.cluster.local:5000/health
        # Test pipeline execution
        python -c "from kfp import Client; c = Client(); print('Kubeflow OK')"

    - name: Notify deployment success
      uses: 8398a7/action-slack@v3
      with:
        status: success
        text: "Staging deployment completed successfully"
```

### Production Deployment

```yaml
deploy-production:
  runs-on: ubuntu-latest
  environment: production
  steps:
    - uses: actions/checkout@v3

    - name: Configure kubectl
      uses: azure/k8s-set-context@v3
      with:
        method: kubeconfig
        kubeconfig: ${{ secrets.PRODUCTION_KUBECONFIG }}

    - name: Deploy with canary strategy
      run: |
        # Deploy new version with 10% traffic
        kubectl apply -f infra/helm/kserve/values-production-canary.yaml

        # Wait for deployment stability
        kubectl wait --for=condition=available --timeout=600s deployment/fraud-model-v2

        # Run canary tests
        ./scripts/test_canary_deployment.sh

        # Gradually increase traffic
        kubectl apply -f infra/helm/kserve/values-production-50.yaml
        # ... additional traffic increases

    - name: Run production validation
      run: |
        # Comprehensive production tests
        ./scripts/test_production_deployment.sh

    - name: Notify stakeholders
      uses: 8398a7/action-slack@v3
      with:
        status: success
        channel: '#production-deployments'
        text: "Production deployment completed - v${{ github.sha }}"
```

## Security & Compliance

### Secret Management

```yaml
# Use GitHub Environments for secrets
environments:
  staging:
    secrets:
      - STAGING_KUBECONFIG
      - DOCKER_REGISTRY_TOKEN
  production:
    secrets:
      - PRODUCTION_KUBECONFIG
      - SLACK_WEBHOOK
```

### Access Controls

- **Branch Protection**: Require CI passing for merges
- **Required Reviews**: PR reviews before merge
- **Environment Protection**: Manual approval for production
- **Secret Scanning**: Automated detection of exposed secrets

### Compliance Checks

```yaml
# Dependency license checking
- name: License compliance
  run: |
    pip install pip-licenses
    pip-licenses --format=json | jq '.[] | select(.License == "GPL")' | jq -e 'length > 0' && exit 1 || echo "License check passed"
```

## 📊 Monitoring & Analytics

### Pipeline Metrics

**CI/CD Metrics Tracked**:
- **Build Success Rate**: Percentage of successful builds
- **Deployment Frequency**: How often deployments occur
- **Lead Time**: Time from commit to production
- **Mean Time to Recovery**: Time to fix failed deployments

### Dashboard Integration

```yaml
# Send metrics to monitoring system
- name: Send deployment metrics
  run: |
    curl -X POST ${{ secrets.METRICS_WEBHOOK }} \
      -H "Content-Type: application/json" \
      -d '{
        "event": "deployment",
        "environment": "${{ github.event.inputs.environment }}",
        "commit": "${{ github.sha }}",
        "timestamp": "'$(date -Iseconds)'"
      }'
```

## Failure Handling

### CI Failure Response

1. **Immediate Notification**: Alert team via Slack/email
2. **Failure Analysis**: Provide detailed failure logs
3. **Rollback Preparation**: Prepare rollback procedures
4. **Investigation**: Assign team member for investigation

### CD Failure Response

1. **Stop Deployment**: Halt deployment process
2. **Alert Stakeholders**: Notify relevant teams
3. **Rollback**: Automatically rollback to previous version
4. **Investigation**: Detailed post-mortem analysis

### Automated Rollback

```yaml
# Rollback on deployment failure
- name: Rollback on failure
  if: failure()
  run: |
    # Rollback Helm releases
    helm rollback mlflow 1 -n fraud-infra
    helm rollback feast 1 -n fraud-infra

    # Notify rollback completion
    curl -X POST ${{ secrets.SLACK_WEBHOOK }} \
      -H "Content-Type: application/json" \
      -d '{"text": "Automatic rollback completed due to deployment failure"}'
```

## Pipeline Maintenance

### Regular Updates

- **Action Versions**: Keep GitHub Actions up to date
- **Dependency Updates**: Update base images and dependencies
- **Security Patches**: Apply security patches promptly
- **Performance Optimization**: Optimize pipeline execution time

### Troubleshooting

```bash
# Debug workflow runs
# Check Actions tab in GitHub repository
# View detailed logs for each step
# Use tmate for SSH debugging (if enabled)

# Common issues:
# 1. Resource limits exceeded
# 2. Network timeouts
# 3. Dependency conflicts
# 4. Secret access issues
```

### Performance Optimization

- **Parallel Jobs**: Run independent jobs in parallel
- **Caching**: Cache dependencies and build artifacts
- **Conditional Execution**: Skip unnecessary steps
- **Resource Optimization**: Use appropriate runner sizes

## Best Practices

### Pipeline Design
1. **Fast Feedback**: Fail fast, provide clear error messages
2. **Incremental Testing**: Test changes incrementally
3. **Environment Parity**: Keep environments as similar as possible
4. **Immutable Artifacts**: Build once, deploy everywhere

### Security
1. **Least Privilege**: Use minimal required permissions
2. **Secret Rotation**: Regularly rotate secrets and tokens
3. **Vulnerability Scanning**: Scan all dependencies and images
4. **Audit Logging**: Log all deployment and access activities

### Reliability
1. **Idempotent Operations**: Ensure operations can be repeated safely
2. **Graceful Degradation**: Handle partial failures appropriately
3. **Monitoring Integration**: Integrate with monitoring systems
4. **Documentation**: Keep pipeline documentation current

## 📚 Related Documentation

- [Deployment Scripts](../scripts/README.md)
- [Infrastructure Overview](../infra/README.md)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Security Best Practices](../../docs/security.md)

These CI/CD pipelines provide **automated, secure, and reliable** delivery of the fraud detection MLOps platform, ensuring high code quality and fast, safe deployments across all environments.