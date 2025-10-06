FROM ubuntu:20.04


# Use an official Python runtime as a parent image
FROM python:3.8-slim

# Install basic tools
RUN apt-get update \
    && apt-get install -y python3 python3-pip \
    && apt-get install -y --no-install-recommends \
    curl \
    wget \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory to /app
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app





# Install required packages
RUN pip install rapidocr-onnxruntime


# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Make port 80 available to the world outside this container
EXPOSE 4443

# Make port 80 available to the world outside this container
EXPOSE 4443

# Run chatgptsql.py when the container launches
CMD ["python3", "rag_nz_info.py"]
