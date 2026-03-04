import os
import boto3
from botocore.exceptions import NoCredentialsError, PartialCredentialsError

class AWSManager:
    """
    Handles interactions with AWS services such as S3.
    """
    def __init__(self):
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self.bucket_name = os.getenv('S3_BUCKET_NAME')
        # Boto3 will automatically look for AWS_ACCESS_KEY_ID & AWS_SECRET_ACCESS_KEY from environment variables
        self.s3_client = boto3.client('s3', region_name=self.region)

    def upload_file_to_s3(self, file_path, object_name=None):
        """
        Uploads a local file to S3 bucket.
        """
        if not self.bucket_name:
            print("S3_BUCKET_NAME is not set in environment variables.")
            return False
            
        if object_name is None:
            object_name = os.path.basename(file_path)

        try:
            print(f"Uploading {file_path} to s3://{self.bucket_name}/{object_name}...")
            self.s3_client.upload_file(file_path, self.bucket_name, object_name)
            print("Upload successful.")
            return True
            
        except FileNotFoundError:
            print(f"The file {file_path} was not found.")
            return False
        except NoCredentialsError:
            print("AWS credentials not available.")
            return False
        except PartialCredentialsError:
            print("Incomplete AWS credentials provided.")
            return False
        except Exception as e:
            print(f"Error uploading to S3: {e}")
            return False
