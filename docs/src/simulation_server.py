#!/usr/bin/env python3
# Minimal simulation server that polls SQS and logs actions. Replace with PettingZoo env for full MARL.
import os, json, time, logging
import boto3
logging.basicConfig(level=logging.INFO)
sqs = boto3.client('sqs', region_name=os.environ.get('AWS_REGION','ap-southeast-1'))
QUEUE_URL = os.environ.get('SQS_QUEUE_URL','')
if not QUEUE_URL:
    logging.warning("SQS_QUEUE_URL not set; set it from CloudFormation Outputs or environment.")
def main():
    logging.info("Simulation server started (minimal). Polling queue: %s", QUEUE_URL)
    while True:
        try:
            msgs = sqs.receive_message(QueueUrl=QUEUE_URL, MaxNumberOfMessages=1, WaitTimeSeconds=5) if QUEUE_URL else {}
            if 'Messages' in msgs:
                for m in msgs['Messages']:
                    body = json.loads(m['Body'])
                    logging.info("Received task: %s", body)
                    sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=m['ReceiptHandle'])
            else:
                time.sleep(1)
        except Exception as e:
            logging.exception("Error in simulation loop: %s", e)
            time.sleep(5)
if __name__ == '__main__':
    main()