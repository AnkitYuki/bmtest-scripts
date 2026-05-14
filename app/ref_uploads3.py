#!/usr/bin/env python3

import boto3
import os
import sys

#from datetime import datetime

def upload_results_to_s3(filetype, file):
    """
    uploads to S3 named bucket/folder/filetype/file
    """

    s3_bucket = f"cw-genai-bm-results"
    folder_metadata = f"summary/metadata"
    folder_averages = f"summary/averaged"
    folder_insights = f"summary/insights"
    folder_quality  = f"quality/averaged"

    folder_runs = f"runs"

    s3 = boto3.client('s3')
    abs_file = os.path.abspath(file)
    base_file = os.path.basename(file)
    print (f"{file, abs_file, base_file}")

    if (filetype == f"metadata"):
         s3.upload_file(str(abs_file), s3_bucket, f"{folder_metadata}/{base_file}")
         print(f"Uploaded to s3://{s3_bucket}/{folder_metadata}/{base_file}") 
    elif (filetype == f"averages"):
         s3.upload_file(str(abs_file), s3_bucket, f"{folder_averages}/{base_file}")
         print(f"Uploaded to s3://{s3_bucket}/{folder_averages}/{base_file}")    
    elif (filetype == f"runs"):
         s3.upload_file(str(abs_file), s3_bucket, f"{folder_runs}/{base_file}")
         print(f"Uploaded to s3://{s3_bucket}/{folder_runs}/{base_file}")
    elif (filetype == f"insights"):
         s3.upload_file(str(abs_file), s3_bucket, f"{folder_insights}/{base_file}")
         print(f"Uploaded to s3://{s3_bucket}/{folder_runs}/{base_file}")
    elif (filetype == f"quality"):
         s3.upload_file(str(abs_file), s3_bucket, f"{folder_quality}/{base_file}")
         print(f"Uploaded to s3://{s3_bucket}/{folder_quality}/{base_file}")
    else : 
         print ("Error: filetype needs to be one of metadata/averages/runs keyword")

    return

def main():
    if len(sys.argv) < 2:
        print("Error: Missing run_id_val argument.")
        print("Usage: sudo python3 upload_s3.py <run_id_val>")
        sys.exit(1)

    run_id = sys.argv[1]

#   print(f"Uploaded to {run_id}_metadata.json")
    upload_results_to_s3("metadata", f"{run_id}_metadata.json")
    upload_results_to_s3("quality", f"{run_id}_quality.csv")
    upload_results_to_s3("quality", f"{run_id}_report.pdf")


#    upload_results_to_s3("runs", "cw-ngpu-p-2026-05-05T1125-1_rundata.csv")
#    upload_results_to_s3("insights", "cw-ngpu-p-2026-05-05T1125_insights.csv")

if __name__ == "__main__":
    main()

