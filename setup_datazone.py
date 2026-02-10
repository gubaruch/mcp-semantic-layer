#!/usr/bin/env python3
"""
Automated DataZone setup script.
Creates domain, project, and publishes Glue tables as assets.
"""

import boto3
import time
from botocore.exceptions import ClientError

def setup_datazone(region='us-east-1', glue_database='governed_truth_db'):
    """Set up DataZone domain and publish assets."""
    
    session = boto3.Session(region_name=region)
    datazone = session.client('datazone')
    sts = session.client('sts')
    
    account_id = sts.get_caller_identity()['Account']
    
    print("=" * 60)
    print("DataZone Setup")
    print("=" * 60)
    
    # Step 1: Create DataZone Domain
    print("\n1. Creating DataZone Domain...")
    domain_name = "governed-truth-domain"
    
    try:
        # Check if domain already exists
        domains = datazone.list_domains()
        existing_domain = None
        for domain in domains.get('items', []):
            if domain.get('name') == domain_name:
                existing_domain = domain
                print(f"   Domain already exists: {domain['id']}")
                break
        
        if not existing_domain:
            # Create new domain
            response = datazone.create_domain(
                name=domain_name,
                description="Governed Truth MCP Demo Domain",
                domainExecutionRole=f"arn:aws:iam::{account_id}:role/service-role/AmazonDataZoneServiceRole"
            )
            domain_id = response['id']
            print(f"   Created domain: {domain_id}")
            
            # Wait for domain to be available
            print("   Waiting for domain to be available...")
            time.sleep(30)
        else:
            domain_id = existing_domain['id']
    
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'AccessDeniedException':
            print("\n❌ ERROR: You need DataZone permissions to create a domain.")
            print("\nManual steps required:")
            print("1. Go to: https://console.aws.amazon.com/datazone/home?region=us-east-1")
            print("2. Click 'Create domain'")
            print("3. Name: governed-truth-domain")
            print("4. Copy the Domain ID and update .env file")
            return None
        raise
    
    # Step 2: Create Project
    print("\n2. Creating DataZone Project...")
    project_name = "governed-truth-project"
    
    try:
        # List existing projects
        projects = datazone.list_projects(domainIdentifier=domain_id)
        existing_project = None
        for project in projects.get('items', []):
            if project.get('name') == project_name:
                existing_project = project
                print(f"   Project already exists: {project['id']}")
                break
        
        if not existing_project:
            response = datazone.create_project(
                domainIdentifier=domain_id,
                name=project_name,
                description="Governed Truth MCP Demo Project"
            )
            project_id = response['id']
            print(f"   Created project: {project_id}")
        else:
            project_id = existing_project['id']
    
    except ClientError as e:
        print(f"   Warning: Could not create project: {e}")
        print("   You may need to create the project manually in the console")
        project_id = None
    
    # Step 3: Create Glue Data Source
    print("\n3. Creating Glue Data Source...")
    
    try:
        if project_id:
            response = datazone.create_data_source(
                domainIdentifier=domain_id,
                projectIdentifier=project_id,
                name="governed-truth-glue-source",
                type="GLUE",
                configuration={
                    "glueRunConfiguration": {
                        "relationalFilterConfigurations": [
                            {
                                "databaseName": glue_database,
                                "filterExpressions": []
                            }
                        ]
                    }
                },
                enableSetting="ENABLED"
            )
            data_source_id = response['id']
            print(f"   Created data source: {data_source_id}")
            
            # Run the data source to publish assets
            print("   Running data source to publish assets...")
            datazone.start_data_source_run(
                domainIdentifier=domain_id,
                dataSourceIdentifier=data_source_id
            )
            print("   Data source run started (this may take a few minutes)")
        else:
            print("   Skipping data source creation (no project)")
    
    except ClientError as e:
        print(f"   Warning: Could not create data source: {e}")
        print("   You may need to add the data source manually in the console")
    
    # Print summary
    print("\n" + "=" * 60)
    print("SETUP COMPLETE")
    print("=" * 60)
    print(f"\nDataZone Domain ID: {domain_id}")
    print(f"\nUpdate your .env file with:")
    print(f"DATAZONE_DOMAIN_ID={domain_id}")
    
    print("\n⚠️  Additional Manual Steps:")
    print("1. Wait for data source run to complete (~5 minutes)")
    print("2. In DataZone console, verify assets are published")
    print("3. Subscribe to the published assets in your project")
    print("4. Run Data Quality evaluations:")
    print("   python samples/deploy.py --stack-name governed-truth-demo --region us-east-1")
    
    return domain_id


if __name__ == "__main__":
    domain_id = setup_datazone()
    
    if domain_id:
        # Update .env file
        import os
        env_path = os.path.join(os.path.dirname(__file__), '.env')
        
        with open(env_path, 'r') as f:
            env_content = f.read()
        
        env_content = env_content.replace(
            'DATAZONE_DOMAIN_ID=dzd_REPLACE_WITH_YOUR_DOMAIN_ID',
            f'DATAZONE_DOMAIN_ID={domain_id}'
        )
        
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print(f"\n✅ Updated .env file with Domain ID: {domain_id}")
