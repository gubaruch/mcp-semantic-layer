#!/usr/bin/env python3
"""
Fix DataZone domain by recreating it with the proper service role.
"""

import boto3
import time
from botocore.exceptions import ClientError

def fix_datazone_domain():
    """Delete and recreate DataZone domain with proper role."""
    
    region = 'us-east-1'
    session = boto3.Session(region_name=region)
    datazone = session.client('datazone')
    sts = session.client('sts')
    
    account_id = sts.get_caller_identity()['Account']
    role_arn = f"arn:aws:iam::{account_id}:role/service-role/AmazonDataZoneServiceRole"
    
    print("=" * 60)
    print("Fixing DataZone Domain")
    print("=" * 60)
    
    # Step 1: Delete existing domain
    print("\n1. Deleting existing domain...")
    try:
        domains = datazone.list_domains()
        for domain in domains.get('items', []):
            if 'governed-truth' in domain.get('name', '').lower():
                domain_id = domain['id']
                print(f"   Found domain: {domain_id}")
                
                try:
                    datazone.delete_domain(identifier=domain_id)
                    print(f"   ✓ Deleted domain: {domain_id}")
                    print("   Waiting for deletion to complete...")
                    time.sleep(10)
                except ClientError as e:
                    if 'ResourceInUseException' in str(e):
                        print("   ⚠ Domain has resources, deleting projects first...")
                        
                        # Delete projects
                        projects = datazone.list_projects(domainIdentifier=domain_id)
                        for project in projects.get('items', []):
                            try:
                                datazone.delete_project(
                                    domainIdentifier=domain_id,
                                    identifier=project['id']
                                )
                                print(f"   ✓ Deleted project: {project['id']}")
                            except Exception as pe:
                                print(f"   ⚠ Could not delete project: {pe}")
                        
                        time.sleep(5)
                        
                        # Try domain deletion again
                        try:
                            datazone.delete_domain(identifier=domain_id)
                            print(f"   ✓ Deleted domain: {domain_id}")
                            time.sleep(10)
                        except Exception as de:
                            print(f"   ❌ Could not delete domain: {de}")
                            print("\n   Manual cleanup required:")
                            print(f"   1. Go to DataZone console")
                            print(f"   2. Delete all projects in domain {domain_id}")
                            print(f"   3. Delete the domain")
                            print(f"   4. Run this script again")
                            return None
                    else:
                        raise
    
    except ClientError as e:
        print(f"   Error: {e}")
    
    # Step 2: Create new domain with proper role
    print("\n2. Creating new domain with service role...")
    try:
        response = datazone.create_domain(
            name='governed-truth-domain',
            description='Governed Truth MCP Demo Domain',
            domainExecutionRole=role_arn
        )
        domain_id = response['id']
        print(f"   ✓ Created domain: {domain_id}")
        print("   Waiting for domain to be available...")
        time.sleep(30)
        
    except ClientError as e:
        print(f"   ❌ Error creating domain: {e}")
        return None
    
    # Step 3: Create project
    print("\n3. Creating project...")
    try:
        response = datazone.create_project(
            domainIdentifier=domain_id,
            name='governed-truth-project',
            description='Governed Truth MCP Demo Project'
        )
        project_id = response['id']
        print(f"   ✓ Created project: {project_id}")
    
    except ClientError as e:
        print(f"   ⚠ Warning: {e}")
        project_id = None
    
    # Step 4: Update .env file
    print("\n4. Updating .env file...")
    import os
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    
    with open(env_path, 'r') as f:
        env_content = f.read()
    
    # Replace old domain ID with new one
    import re
    env_content = re.sub(
        r'DATAZONE_DOMAIN_ID=dzd-\w+',
        f'DATAZONE_DOMAIN_ID={domain_id}',
        env_content
    )
    
    with open(env_path, 'w') as f:
        f.write(env_content)
    
    print(f"   ✓ Updated .env with new domain ID")
    
    print("\n" + "=" * 60)
    print("✅ DOMAIN FIXED")
    print("=" * 60)
    print(f"\nNew Domain ID: {domain_id}")
    if project_id:
        print(f"Project ID: {project_id}")
    
    print("\nNext steps:")
    print("1. Refresh DataZone console")
    print("2. You should now be able to log in")
    print("3. Create environment and data source")
    print(f"\nConsole URL:")
    print(f"https://console.aws.amazon.com/datazone/home?region={region}#/domains/{domain_id}")
    
    return domain_id

if __name__ == "__main__":
    try:
        fix_datazone_domain()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
