#!/usr/bin/env python3
"""
Deployment script for AWS Governed-Truth MCP Server demo environment.

This script:
1. Deploys CloudFormation stack (S3, Glue, Athena, IAM)
2. Uploads sample data to S3
3. Creates Glue Data Quality rulesets
4. Sets up DataZone domain and publishes assets
5. Runs initial DQ evaluations
6. Generates .env configuration file

Usage:
    python deploy.py --stack-name governed-truth-demo --region us-east-1
    python deploy.py --destroy --stack-name governed-truth-demo
"""

import argparse
import json
import sys
import time
from pathlib import Path

import boto3
from botocore.exceptions import ClientError


class GovernedTruthDeployer:
    """Deploys the Governed-Truth MCP demo environment."""

    def __init__(self, stack_name: str, region: str):
        self.stack_name = stack_name
        self.region = region
        self.session = boto3.Session(region_name=region)
        self.cfn = self.session.client("cloudformation")
        self.s3 = self.session.client("s3")
        self.glue = self.session.client("glue")
        self.datazone = self.session.client("datazone")
        self.account_id = self.session.client("sts").get_caller_identity()["Account"]

        # Paths
        self.base_path = Path(__file__).parent
        self.data_path = self.base_path / "data"
        self.infra_path = self.base_path / "infrastructure"

    def deploy_cloudformation(self) -> dict:
        """Deploy the CloudFormation stack."""
        print(f"Deploying CloudFormation stack: {self.stack_name}")

        template_path = self.infra_path / "cloudformation.yaml"
        with open(template_path) as f:
            template_body = f.read()

        try:
            # Check if stack exists
            self.cfn.describe_stacks(StackName=self.stack_name)
            # Update existing stack
            print("  Stack exists, updating...")
            self.cfn.update_stack(
                StackName=self.stack_name,
                TemplateBody=template_body,
                Parameters=[
                    {"ParameterKey": "EnvironmentName", "ParameterValue": self.stack_name}
                ],
                Capabilities=["CAPABILITY_NAMED_IAM"],
            )
            waiter = self.cfn.get_waiter("stack_update_complete")
        except ClientError as e:
            if "does not exist" in str(e):
                # Create new stack
                print("  Creating new stack...")
                self.cfn.create_stack(
                    StackName=self.stack_name,
                    TemplateBody=template_body,
                    Parameters=[
                        {"ParameterKey": "EnvironmentName", "ParameterValue": self.stack_name}
                    ],
                    Capabilities=["CAPABILITY_NAMED_IAM"],
                )
                waiter = self.cfn.get_waiter("stack_create_complete")
            elif "No updates are to be performed" in str(e):
                print("  No updates needed")
                return self._get_stack_outputs()
            else:
                raise

        print("  Waiting for stack operation to complete...")
        waiter.wait(StackName=self.stack_name)
        print("  Stack deployed successfully!")

        return self._get_stack_outputs()

    def _get_stack_outputs(self) -> dict:
        """Get CloudFormation stack outputs."""
        response = self.cfn.describe_stacks(StackName=self.stack_name)
        outputs = {}
        for output in response["Stacks"][0].get("Outputs", []):
            outputs[output["OutputKey"]] = output["OutputValue"]
        return outputs

    def upload_sample_data(self, data_bucket: str):
        """Upload sample CSV files to S3."""
        print(f"Uploading sample data to s3://{data_bucket}/")

        data_files = {
            "customers_good.csv": "customers_good/",
            "customers_bad.csv": "customers_bad/",
            "transactions.csv": "transactions/",
            "products.csv": "products/",
        }

        for filename, prefix in data_files.items():
            file_path = self.data_path / filename
            if file_path.exists():
                s3_key = f"{prefix}{filename}"
                print(f"  Uploading {filename} -> {s3_key}")
                self.s3.upload_file(str(file_path), data_bucket, s3_key)
            else:
                print(f"  Warning: {filename} not found, skipping")

        print("  Sample data uploaded!")

    def create_glue_dq_rulesets(self, database_name: str):
        """Create Glue Data Quality rulesets."""
        print("Creating Glue Data Quality rulesets...")

        rulesets_path = self.infra_path / "glue_dq_rulesets.json"
        with open(rulesets_path) as f:
            rulesets_config = json.load(f)

        for ruleset in rulesets_config["rulesets"]:
            ruleset_name = ruleset["name"]
            target_table = ruleset["target_table"]["table"]
            dqdl = ruleset["dqdl_ruleset"]

            try:
                # Check if ruleset exists
                self.glue.get_data_quality_ruleset(Name=ruleset_name)
                print(f"  Updating ruleset: {ruleset_name}")
                self.glue.update_data_quality_ruleset(
                    Name=ruleset_name,
                    Ruleset=dqdl,
                )
            except ClientError as e:
                if "EntityNotFoundException" in str(e):
                    print(f"  Creating ruleset: {ruleset_name}")
                    self.glue.create_data_quality_ruleset(
                        Name=ruleset_name,
                        Description=ruleset["description"],
                        Ruleset=dqdl,
                        TargetTable={
                            "DatabaseName": database_name,
                            "TableName": target_table,
                        },
                    )
                else:
                    raise

        print("  Data Quality rulesets created!")

    def run_dq_evaluations(self, database_name: str, role_arn: str):
        """Run initial Data Quality evaluations."""
        print("Running Data Quality evaluations...")

        tables = ["customers_good", "customers_bad", "transactions", "products"]
        run_ids = []

        for table in tables:
            ruleset_name = f"{table.replace('_bad', '').replace('_good', '')}_quality_ruleset"
            if table == "customers_good" or table == "customers_bad":
                ruleset_name = "customers_quality_ruleset"

            try:
                print(f"  Starting DQ evaluation for {table}...")
                response = self.glue.start_data_quality_ruleset_evaluation_run(
                    DataSource={
                        "GlueTable": {
                            "DatabaseName": database_name,
                            "TableName": table,
                        }
                    },
                    Role=role_arn,
                    RulesetNames=[ruleset_name],
                )
                run_ids.append((table, response["RunId"]))
            except ClientError as e:
                print(f"  Warning: Could not start DQ for {table}: {e}")

        # Wait for evaluations to complete
        if run_ids:
            print("  Waiting for evaluations to complete...")
            for table, run_id in run_ids:
                self._wait_for_dq_run(run_id, table)

        print("  Data Quality evaluations complete!")

    def _wait_for_dq_run(self, run_id: str, table: str, timeout: int = 300):
        """Wait for a DQ evaluation run to complete."""
        start_time = time.time()
        while time.time() - start_time < timeout:
            response = self.glue.get_data_quality_ruleset_evaluation_run(RunId=run_id)
            status = response["Status"]
            if status == "SUCCEEDED":
                score = response.get("Score", 0)
                print(f"    {table}: Score = {score:.2%}")
                return
            elif status in ("FAILED", "CANCELLED", "ERROR"):
                print(f"    {table}: {status}")
                return
            time.sleep(5)
        print(f"    {table}: Timeout waiting for evaluation")

    def setup_datazone(self) -> dict:
        """Set up DataZone domain and project (manual guidance)."""
        print("\n" + "=" * 60)
        print("DATAZONE SETUP (Manual Steps Required)")
        print("=" * 60)
        print("""
DataZone requires manual setup through the AWS Console:

1. Create a DataZone Domain:
   - Go to AWS DataZone Console
   - Create domain named: governed-truth-domain
   - Note the Domain ID (dzd_xxxxxxxxxx)

2. Create a Project:
   - Within the domain, create project: governed-truth-project
   - Add yourself as a project member

3. Publish Glue Tables as Assets:
   - In the project, go to "Data sources"
   - Add AWS Glue as a data source
   - Select database: governed_truth_db
   - Publish tables: customers_good, transactions, products

4. Configure Data Quality Publishing:
   - Enable "Publish data quality results to DataZone"
   - Map Glue DQ results to GlueDQ form type

5. Create Glossary Terms:
   - Create glossary: "Business Glossary"
   - Add terms: "Customer", "Transaction", "Revenue", "PII"
   - Link terms to relevant assets

After completing these steps, update your .env file with:
   DATAZONE_DOMAIN_ID=<your-domain-id>
""")
        return {}

    def generate_env_file(self, outputs: dict):
        """Generate .env file for the MCP server."""
        print("Generating .env configuration file...")

        env_content = f"""# AWS Governed-Truth MCP Server Configuration
# Generated by deploy.py

# AWS Region
AWS_REGION={self.region}

# DataZone Configuration (update after manual setup)
DATAZONE_DOMAIN_ID=dzd_REPLACE_WITH_YOUR_DOMAIN_ID

# Athena Configuration
ATHENA_WORKGROUP={outputs.get('AthenaWorkgroupName', f'{self.stack_name}-workgroup')}
ATHENA_OUTPUT_LOCATION={outputs.get('AthenaOutputLocation', f's3://{self.stack_name}-athena-results-{self.account_id}/results/')}

# Trust Gate Threshold
TRUST_GATE_THRESHOLD=0.85

# Stack Information
DATA_BUCKET={outputs.get('DataBucketName', '')}
GLUE_DATABASE={outputs.get('GlueDatabaseName', 'governed_truth_db')}
MCP_ROLE_ARN={outputs.get('MCPServerRoleArn', '')}
"""

        env_path = self.base_path.parent / ".env"
        with open(env_path, "w") as f:
            f.write(env_content)

        print(f"  Created {env_path}")
        print("  NOTE: Update DATAZONE_DOMAIN_ID after manual DataZone setup")

    def destroy(self):
        """Destroy the CloudFormation stack and clean up."""
        print(f"Destroying stack: {self.stack_name}")

        # Get bucket names before deletion
        try:
            outputs = self._get_stack_outputs()
            data_bucket = outputs.get("DataBucketName")
            athena_bucket = outputs.get("AthenaResultsBucketName")

            # Empty S3 buckets
            for bucket in [data_bucket, athena_bucket]:
                if bucket:
                    print(f"  Emptying bucket: {bucket}")
                    self._empty_bucket(bucket)

        except ClientError:
            pass

        # Delete stack
        print("  Deleting CloudFormation stack...")
        self.cfn.delete_stack(StackName=self.stack_name)
        waiter = self.cfn.get_waiter("stack_delete_complete")
        waiter.wait(StackName=self.stack_name)
        print("  Stack deleted successfully!")

    def _empty_bucket(self, bucket_name: str):
        """Empty an S3 bucket."""
        try:
            paginator = self.s3.get_paginator("list_objects_v2")
            for page in paginator.paginate(Bucket=bucket_name):
                if "Contents" in page:
                    objects = [{"Key": obj["Key"]} for obj in page["Contents"]]
                    self.s3.delete_objects(
                        Bucket=bucket_name,
                        Delete={"Objects": objects},
                    )
        except ClientError as e:
            print(f"    Warning: Could not empty bucket {bucket_name}: {e}")

    def deploy(self):
        """Run full deployment."""
        print("=" * 60)
        print("AWS Governed-Truth MCP Server - Deployment")
        print("=" * 60)
        print(f"Stack Name: {self.stack_name}")
        print(f"Region: {self.region}")
        print(f"Account: {self.account_id}")
        print("=" * 60 + "\n")

        # Step 1: Deploy CloudFormation
        outputs = self.deploy_cloudformation()

        # Step 2: Upload sample data
        data_bucket = outputs.get("DataBucketName")
        if data_bucket:
            self.upload_sample_data(data_bucket)

        # Step 3: Create Glue DQ rulesets
        database_name = outputs.get("GlueDatabaseName", "governed_truth_db")
        self.create_glue_dq_rulesets(database_name)

        # Step 4: Run initial DQ evaluations
        role_arn = outputs.get("MCPServerRoleArn")
        if role_arn:
            self.run_dq_evaluations(database_name, role_arn)

        # Step 5: Generate .env file
        self.generate_env_file(outputs)

        # Step 6: DataZone setup guidance
        self.setup_datazone()

        print("\n" + "=" * 60)
        print("DEPLOYMENT COMPLETE")
        print("=" * 60)
        print(f"""
Next steps:
1. Complete manual DataZone setup (see above)
2. Update .env with your DataZone Domain ID
3. Run the MCP server: python server.py
4. Test with: python samples/tests/test_scenarios.py
""")


def main():
    parser = argparse.ArgumentParser(
        description="Deploy AWS Governed-Truth MCP Server demo environment"
    )
    parser.add_argument(
        "--stack-name",
        default="governed-truth-demo",
        help="CloudFormation stack name",
    )
    parser.add_argument(
        "--region",
        default="us-east-1",
        help="AWS region",
    )
    parser.add_argument(
        "--destroy",
        action="store_true",
        help="Destroy the stack instead of deploying",
    )

    args = parser.parse_args()

    deployer = GovernedTruthDeployer(args.stack_name, args.region)

    if args.destroy:
        deployer.destroy()
    else:
        deployer.deploy()


if __name__ == "__main__":
    main()
