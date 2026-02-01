import yaml
import os
from kubernetes import client, config

def deploy_model(model_uri: str, model_name: str = "fraud-model") -> str:
    """
    Deploy model to KServe with canary support.
    """
    # Load kube config
    config.load_incluster_config()  # Or load from file in dev

    api = client.CustomObjectsApi()

    # InferenceService spec
    isvc = {
        "apiVersion": "serving.kserve.io/v1beta1",
        "kind": "InferenceService",
        "metadata": {
            "name": model_name,
            "namespace": "fraud-infra"
        },
        "spec": {
            "predictor": {
                "model": {
                    "modelFormat": {
                        "name": "sklearn",
                        "version": "0"
                    },
                    "storageUri": model_uri,
                    "resources": {
                        "requests": {"cpu": "100m", "memory": "256Mi"},
                        "limits": {"cpu": "500m", "memory": "1Gi"}
                    }
                }
            }
        }
    }

    # Create or update InferenceService
    try:
        api.create_namespaced_custom_object(
            group="serving.kserve.io",
            version="v1beta1",
            namespace="fraud-infra",
            plural="inferenceservices",
            body=isvc
        )
        print(f"InferenceService {model_name} created")
    except client.exceptions.ApiException as e:
        if e.status == 409:
            # Update existing
            api.patch_namespaced_custom_object(
                group="serving.kserve.io",
                version="v1beta1",
                namespace="fraud-infra",
                plural="inferenceservices",
                name=model_name,
                body=isvc
            )
            print(f"InferenceService {model_name} updated")
        else:
            raise

    # Return endpoint
    return f"http://{model_name}.fraud-infra.svc.cluster.local/v1/models/{model_name}:predict"

if __name__ == "__main__":
    url = deploy_model("s3://mlflow-artifacts/1/model", "fraud-v1")
    print(url)