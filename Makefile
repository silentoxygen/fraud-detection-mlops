.PHONY: test lint format build push deploy clean

# Variables
REGISTRY ?= localhost:5000
TAG ?= latest
KUBEFLOW_HOST ?= http://localhost:8080

# Test
test:
	pytest pipelines/components/ -v --cov=pipelines/components/

# Lint
lint:
	flake8 pipelines/components/ models/ --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 pipelines/components/ models/ --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

# Format
format:
	black pipelines/components/ models/

# Build images
build:
	docker build -f pipelines/components/Dockerfile.ingest -t $(REGISTRY)/fraud-ingest:$(TAG) .
	docker build -f pipelines/components/Dockerfile.validate -t $(REGISTRY)/fraud-validate:$(TAG) .
	docker build -f models/training/Dockerfile -t $(REGISTRY)/fraud-training:$(TAG) .
	docker build -f models/inference/Dockerfile -t $(REGISTRY)/fraud-inference:$(TAG) .

# Push images
push: build
	docker push $(REGISTRY)/fraud-ingest:$(TAG)
	docker push $(REGISTRY)/fraud-validate:$(TAG)
	docker push $(REGISTRY)/fraud-training:$(TAG)
	docker push $(REGISTRY)/fraud-inference:$(TAG)

# Compile pipeline
compile:
	pip install kfp
	python pipelines/pipelines/fraud_detection_pipeline.py

# Deploy pipeline
deploy: compile
	pip install kfp
	python -c "
	import kfp
	client = kfp.Client(host='$(KUBEFLOW_HOST)')
	client.upload_pipeline(pipeline_package_path='fraud_detection_pipeline.yaml', pipeline_name='fraud-detection-pipeline')
	print('Pipeline deployed')
	"

# Run pipeline
run:
	pip install kfp
	python -c "
	import kfp
	client = kfp.Client(host='$(KUBEFLOW_HOST)')
	experiment = client.create_experiment('fraud-experiments')
	run = client.run_pipeline(
		experiment_id=experiment.id,
		job_name='fraud-run-local',
		pipeline_id=client.get_pipeline_id('fraud-detection-pipeline'),
		params={'data_path': 's3://fraud-data/transactions.csv'}
	)
	print(f'Pipeline run: {run.id}')
	"

# Clean
clean:
	docker rmi $(REGISTRY)/fraud-ingest:$(TAG) $(REGISTRY)/fraud-validate:$(TAG) $(REGISTRY)/fraud-training:$(TAG) $(REGISTRY)/fraud-inference:$(TAG) || true
	rm -f fraud_detection_pipeline.yaml

# Security scan
scan:
	trivy fs --format table --output trivy-results.txt .

# Compile monitoring pipeline
compile-monitoring:
	pip install kfp
	python pipelines/pipelines/fraud_monitoring_pipeline.py

# Deploy monitoring pipeline
deploy-monitoring: compile-monitoring
	pip install kfp
	python -c "
	import kfp
	client = kfp.Client(host='$(KUBEFLOW_HOST)')
	client.upload_pipeline(pipeline_package_path='fraud_monitoring_pipeline.yaml', pipeline_name='fraud-monitoring-pipeline')
	print('Monitoring pipeline deployed')
	"

# Deploy Phase 9
deploy-phase9:
	./scripts/deploy_phase9.sh

# Deploy Loki
deploy-loki:
	helm upgrade --install loki grafana/loki \
	  -f infra/helm/loki/values.yaml \
	  --namespace fraud-infra \
	  --wait