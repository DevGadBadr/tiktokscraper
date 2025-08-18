# Use an official Python image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /TikTokScrapper

# Copy the current directory contents into the container at /app
COPY . /TikTokScrapper

# Install any required dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Chrome and Chromedriver
RUN apt-get update && apt-get install -y wget gnupg unzip
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add -
RUN sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
RUN apt-get update && apt-get install -y google-chrome-stable

# Download Chromedriver
RUN wget https://storage.googleapis.com/chrome-for-testing-public/129.0.6668.22/linux64/chromedriver-linux64.zip

# Install zip, unzip, and extract Chromedriver
RUN apt-get update && apt-get install -y zip unzip && \
    unzip chromedriver-linux64.zip && \
    mv chromedriver-linux64/chromedriver /usr/local/bin/

CMD ["python", "tiktokscraper.py"]
