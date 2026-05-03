PROJECT_ID := flurf-492117
REGION := us-central1
IMAGE_NAME := mcp-web-crawler
IMAGE := gcr.io/$(PROJECT_ID)/$(IMAGE_NAME)
TAG := latest
SERVICE_ACCOUNT_KEY := "C:\Users\ADITHYA AS\Downloads\flurf-492117-56bf1cebc98f.json"

.PHONY: auth build push deploy redeploy clean

auth:
	gcloud auth activate-service-account --key-file=$(SERVICE_ACCOUNT_KEY)
	gcloud config set project $(PROJECT_ID)

build:
	docker build -t $(IMAGE):$(TAG) .

push:
	docker push $(IMAGE):$(TAG)

deploy:
	gcloud run deploy $(IMAGE_NAME) \
		--image $(IMAGE):$(TAG) \
		--region $(REGION) \
		--platform managed \
		--port 8080 \
		--memory 2Gi \
		--timeout 300 \
		--allow-unauthenticated
	@echo ""
	@echo "Deployed! URL:"
	@gcloud run services describe $(IMAGE_NAME) --region $(REGION) --format="value(status.url)"

redeploy: auth build push deploy

cloud-build:
	gcloud builds submit --config cloudbuild.yaml --substitutions _REGION=$(REGION) . --timeout=1800
	@echo ""
	@echo "Deployed! URL:"
	@gcloud run services describe $(IMAGE_NAME) --region $(REGION) --format="value(status.url)"

url:
	@gcloud run services describe $(IMAGE_NAME) --region $(REGION) --format="value(status.url)"

clean:
	docker rmi $(IMAGE):$(TAG) 2>/dev/null || true
	docker image prune -f
