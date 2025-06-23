# pull official base image
FROM python:3.11.2

# set work directory
WORKDIR /usr/src/app

# set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# install dependencies
RUN pip install --upgrade pip
COPY ./project/requirements.txt project/.
RUN pip install -r project/requirements.txt

RUN mkdir logs && \
    cd logs && \
    touch celery.log
# copy project
COPY project/ /project/.
