#!/usr/bin/env python3
"""
Create DataZone data source and publish Glue tables as assets.
"""

import boto3
import time
from botocore.exceptions import ClientError

def create_data_source():
    """Create Glue data source in DataZone."""
    
    region = 'us-east-1'
    domain_id = 'dzd-drrffqhrknpmlj'
    glue_database = 'governed_truth_db'
    
    session = boto3.Session(region_name=region)
    datazone = session.client('datazone')
    sts = session.client('sts')
    
    account_id = sts.get_caller_identity()['Account']
    
    print("=" * 60)
    print("Creating DataZone Data Source")
    print("=" * 60)
    
    # Get project ID
    print("\n1. Finding project...")
    projects = datazone.list_projects(domainIdentifier=domain_id)
    project_id = None
    for project in projects.get('items', []):
        if 'governed-truth' in project.get('name', '').lower():
            project_id = project['id']
            print(f"   Found project: {project['name']} ({project_id})")
            break
    
    if not project_id:
        print("   ❌ Project not found!")
        return
    
    # Create environment for the data source
    print("\n2. Creating environment...")
    try:
        # Check if environment exists
        environments = datazone.list_environments(
            domainIdentifier=domain_id,
            projectIdentifier=project_id
        )
        
        env_id = None
        for env in environments.get('items', []):
            if 'glue' in env.get('name', '').lower():
                env_id = env['id']
                print(f"   Environment already exists: {env_id}")
                break
        
        if not env_id:
            # Get environment blueprint
            blueprints = datazone.list_environment_blueprints(domainIdentifier=domain_id)
            glue_blueprint = None
            for bp in blueprints.get('items', []):
                if 'DefaultDataLake' in bp.get('name', ''):
                    glue_blueprint = bp['id']
                    break
            
            if glue_blueprint:
                response = datazone.create_environment(
                    domainIdentifier=domain_id,
                    projectIdentifier=project_id,
                    name='governed-truth-glue-env',
                    environmentBlueprintIdentifier=glue_blueprint,
                    userParameters=[]
                )
                env_id = response['id']
                print(f"   Created environment: {env_id}")
                print("   Waiting for environment to be ready...")
                time.sleep(30)
            else:
                print("   ❌ Could not find DefaultDataLake blueprint")
                return
    
    except ClientError as e:
        print(f"   Error creating environment: {e}")
        return
    
    # Create data source
    print("\n3. Creating Glue data source...")
    try:
        # Check if data source exists
        data_sources = datazone.list_data_sources(
            domainIdentifier=domain_id,
            projectIdentifier=project_id
        )
        
        ds_id = None
        for ds in data_sources.get('items', []):
            if glue_database in ds.get('name', ''):
                ds_id = ds['id']
                print(f"   Data source already exists: {ds_id}")
                break
        
        if not ds_id:
            response = datazone.create_data_source(
                domainIdentifier=domain_id,
                projectIdentifier=project_id,
                environmentIdentifier=env_id,
                name=f'{glue_database}-source',
                type='GLUE',
                configuration={
                    'glueRunConfiguration': {
                        'relationalFilterConfigurations': [
                            {
                                'databaseName': glue_database,
                                'filterExpressions': []
                            }
                        ]
                    }
                },
                enableSetting='ENABLED'
            )
            ds_id = response['id']
            print(f"   Created data source: {ds_id}")
        
        # Run the data source
        print("\n4. Running data source to publish assets...")
        run_response = datazone.start_data_source_run(
            domainIdentifier=domain_id,
            dataSourceIdentifier=ds_id
        )
        run_id = run_response['id']
        print(f"   Started run: {run_id}")
        
        # Wait for run to complete
        print("   Waiting for run to complete (this may take 3-5 minutes)...")
        max_wait = 300  # 5 minutes
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            run_status = datazone.get_data_source_run(
                domainIdentifier=domain_id,
                identifier=run_id
            )
            status = run_status['status']
            
            if status == 'SUCCESS':
                print(f"   ✅ Run completed successfully!")
                
                # List published assets
                assets = run_status.get('dataAssetCount', 0)
                print(f"   Published {assets} assets")
                break
            elif status in ['FAILED', 'CANCELLED']:
                print(f"   ❌ Run {status}")
                error = run_status.get('errorMessage', 'Unknown error')
                print(f"   Error: {error}")
                break
            
            print(f"   Status: {status}...")
            time.sleep(10)
        
    except ClientError as e:
        print(f"   Error: {e}")
        return
    
    print("\n" + "=" * 60)
    print("✅ DATA SOURCE SETUP COMPLETE")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Go to DataZone console to view published assets")
    print("2. Subscribe to assets in your project")
    print("3. Run Data Quality evaluations:")
    print("   python samples/deploy.py --stack-name governed-truth-demo")
    print("4. Test the MCP server:")
    print("   python server.py")

if __name__ == "__main__":
    create_data_source()
