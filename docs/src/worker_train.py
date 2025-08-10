#!/usr/bin/env python3
# Minimal worker that sends random actions to SQS and uploads dummy checkpoints to S3.
import os, json, time, logging, random
import boto3
import torch
logging.basicConfig(level=logging.INFO)
sqs = boto3.client('sqs', region_name=os.environ.get('AWS_REGION','ap-southeast-1'))
s3 = boto3.client('s3', region_name=os.environ.get('AWS_REGION','ap-southeast-1'))
QUEUE_URL = os.environ.get('SQS_QUEUE_URL','')
BUCKET = os.environ.get('S3_BUCKET','')
def main():
    logging.info("Worker started. Queue: %s Bucket: %s", QUEUE_URL, BUCKET)
    for ep in range(1,101):
        actions = [random.randint(0,4) for _ in range(3)]
        if QUEUE_URL:
            sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps({"actions": actions}))
            logging.info("Sent actions: %s (ep=%d)", actions, ep)
        else:
            logging.info("No QUEUE_URL configured, actions not sent.")
        time.sleep(1)
        if ep % 50 == 0 and BUCKET:
            fname = f"agent_ep{ep}.pth"
            torch.save({"episode": ep}, fname)
            s3.upload_file(fname, BUCKET, fname)
            logging.info("Uploaded checkpoint %s", fname)
if __name__ == '__main__':
    main()