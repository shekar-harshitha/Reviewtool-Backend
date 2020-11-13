FROM python:3.8-alpine

RUN mkdir -p /usr/src/app

WORKDIR /usr/src/app

COPY app/ /usr/src/app

# RUN apk add --no-cache git gcc python3-dev gpgme-dev libc-dev
RUN apk add --no-cache git gcc gpgme-dev libc-dev

RUN pip3 install --upgrade pip

RUN pip3 install -r requirements.txt

RUN pip3 install dapr dapr-ext-grpc

ENV ENV <ENV> 

EXPOSE 5000

CMD ["python", "manage.py", "runserver", "--host", "0.0.0.0"]
