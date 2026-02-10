#!/usr/bin/env python3
"""
Create the AmazonDataZoneServiceRole required for DataZone.
"""

import boto3
import json
from botocore.exceptions import ClientError

def create_datazone_service_role():
    """Create the DataZone service role."""
    
    iam = boto3.client('iam')
    
    role_name = 'AmazonDataZoneServiceRole'
    
    print("=" * 60)
    print("Creating DataZone Service Role")
    print("=" * 60)
    
    # Trust policy for DataZone service
    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {
                    "Service": "datazone.amazonaws.com"
                },
                "Action": "sts:AssumeRole"
            }
        ]
    }
    
    # Check if role exists
    try:
        iam.get_role(RoleName=role_name)
        print(f"\n✓ Role already exists: {role_name}")
        role_arn = f"arn:aws:iam::{boto3.client('sts').get_caller_identity()['Account']}:role/service-role/{role_name}"
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchEntity':
            # Create the role
            print(f"\nCreating role: {role_name}")
            response = iam.create_role(
                RoleName=role_name,
                Path='/service-role/',
                AssumeRolePolicyDocument=json.dumps(trust_policy),
                Description='Service role for Amazon DataZone'
            )
            role_arn = response['Role']['Arn']
            print(f"✓ Created role: {role_arn}")
        else:
            raise
    
    # Attach managed policies
    print("\nAttaching policies...")
    
    policies = [
        'arn:aws:iam::aws:policy/AmazonDataZoneFullAccess',
        'arn:aws:iam::aws:policy/service-role/AmazonDataZoneGlueManageAccessRolePolicy'
    ]
    
    for policy_arn in policies:
        try:
            iam.attach_role_policy(
                RoleName=role_name,
                PolicyArn=policy_arn
            )
            print(f"  ✓ Attached: {policy_arn.split('/')[-1]}")
        except ClientError as e:
            if 'EntityAlreadyExists' in str(e) or 'already attached' in str(e):
                print(f"  ✓ Already attached: {policy_arn.split('/')[-1]}")
            else:
                print(f"  ⚠ Warning: {e}")
    
    # Add inline policy for Glue access
    print("\nAdding inline policy for Glue access...")
    
    glue_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "glue:GetDatabase",
                    "glue:GetDatabases",
                    "glue:GetTable",
                    "glue:GetTables",
                    "glue:GetPartition",
                    "glue:GetPartitions",
                    "glue:BatchGetPartition",
                    "glue:GetDataQualityRuleset",
                    "glue:GetDataQualityRulesetEvaluationRun",
                    "glue:ListDataQualityRulesetEvaluationRuns"
                ],
                "Resource": "*"
            },
            {
                "Effect": "Allow",
                "Action": [
                    "s3:GetObject",
                    "s3:ListBucket"
                ],
                "Resource": [
                    "arn:aws:s3:::governed-truth-demo-data-*",
                    "arn:aws:s3:::governed-truth-demo-data-*/*"
                ]
            },
            {
                "Effect": "Allow",
                "Action": [
                    "lakeformation:GetDataAccess",
                    "lakeformation:GrantPermissions"
                ],
                "Resource": "*"
            }
        ]
    }
    
    try:
        iam.put_role_policy(
            RoleName=role_name,
            PolicyName='DataZoneGlueAccess',
            PolicyDocument=json.dumps(glue_policy)
        )
        print("  ✓ Added inline policy: DataZoneGlueAccess")
    except ClientError as e:
        print(f"  ⚠ Warning: {e}")
    
    print("\n" + "=" * 60)
    print("✅ DATAZONE SERVICE ROLE READY")
    print("=" * 60)
    print(f"\nRole ARN: {role_arn}")
    print("\nYou can now:")
    print("1. Go back to DataZone console and refresh the page")
    print("2. Try logging in again")
    print("3. Continue with environment and data source setup")
    
    return role_arn

if __name__ == "__main__":
    try:
        create_datazone_service_role()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
