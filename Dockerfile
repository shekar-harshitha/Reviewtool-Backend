FROM python:3.8-slim

RUN mkdir -p /usr/src/workflow_microservice

WORKDIR /usr/src/workflow_microservice

COPY workflow_microservice/ /usr/src/workflow_microservice

# RUN apk add --no-cache git gcc python3-dev gpgme-dev libc-dev

RUN pip3 install --upgrade pip

RUN pip3 install -r requirements.txt

ENV ENV <ENV> 

EXPOSE 5000

CMD ["python", "manage.py", "runserver", "--no-reload", "--host", "0.0.0.0"]
