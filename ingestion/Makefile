
IMAGE_NAME=stars-ingestion-job
all: build run

build:
	docker build -t $(IMAGE_NAME) .

run:
	docker run --rm \
	  -e GITHUB_TOKEN=$(GITHUB_TOKEN) \
	  -v ~/.config/gcloud:/root/.config/gcloud \
	  -e GOOGLE_APPLICATION_CREDENTIALS=/root/.config/gcloud/application_default_credentials.json \
	  $(IMAGE_NAME)

clean:
	docker image prune -f