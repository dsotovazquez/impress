"""Install the gallery Lambda in the portfolio account. Run with a packaged zip."""
import json
import sys
import time
from pathlib import Path
import boto3

session = boto3.Session(region_name="eu-west-1")
s3, iam, fn, sts = [session.client(x) for x in ("s3", "iam", "lambda", "sts")]
account = sts.get_caller_identity()["Account"]
bucket = "xs-tf-euw1-saga-training-artifacts-df-dev"
name = "impress-brar-architectures"
src = "use_cases/brar/images/architectures/"
out = "use_cases/brar/images/architecture-gallery/"
arn = "arn:aws:s3:::" + bucket
code = Path(sys.argv[1]).read_bytes()
trust = {"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}
policy = {"Version":"2012-10-17","Statement":[
    {"Effect":"Allow","Action":"s3:ListBucket","Resource":arn,"Condition":{"StringEquals":{"s3:prefix":[src,out]}}},
    {"Effect":"Allow","Action":"s3:GetObject","Resource":arn+"/"+src+"*"},
    {"Effect":"Allow","Action":"s3:PutObject","Resource":arn+"/"+out+"*"},
    {"Effect":"Allow","Action":["logs:CreateLogStream","logs:PutLogEvents"],
     "Resource":f"arn:aws:logs:eu-west-1:{account}:log-group:/aws/lambda/{name}:*"}]}
logs = session.client("logs")
group = "/aws/lambda/"+name
try:
    logs.create_log_group(logGroupName=group)
except logs.exceptions.ResourceAlreadyExistsException:
    pass
logs.put_retention_policy(logGroupName=group,retentionInDays=14)
try:
    role = iam.create_role(RoleName=name,AssumeRolePolicyDocument=json.dumps(trust))["Role"]
except iam.exceptions.EntityAlreadyExistsException:
    role = iam.get_role(RoleName=name)["Role"]
    if role["AssumeRolePolicyDocument"] != trust:
        raise RuntimeError("Unexpected trust policy")
iam.put_role_policy(RoleName=name,PolicyName=name,PolicyDocument=json.dumps(policy))
for attempt in range(10):
    try:
        f=fn.create_function(FunctionName=name,Runtime="python3.12",Handler="gallery.handler",
            Role=role["Arn"],Code={"ZipFile":code},Timeout=120,MemorySize=1536,
            Environment={"Variables":{"BUCKET":bucket}})
        break
    except fn.exceptions.ResourceConflictException:
        f=fn.get_function_configuration(FunctionName=name)
        if f["Role"] != role["Arn"]:
            raise RuntimeError("Unexpected function role")
        fn.update_function_code(FunctionName=name,ZipFile=code)
        fn.get_waiter("function_updated_v2").wait(FunctionName=name)
        break
    except fn.exceptions.InvalidParameterValueException as error:
        if "assumed" not in str(error) or attempt==9:
            raise
        time.sleep(3)
fn.get_waiter("function_active_v2").wait(FunctionName=name)
try:
    fn.add_permission(FunctionName=name,StatementId=name,Action="lambda:InvokeFunction",
                      Principal="s3.amazonaws.com",SourceArn=arn,SourceAccount=account)
except fn.exceptions.ResourceConflictException:
    pass
result=fn.invoke(FunctionName=name,Payload=b'{}')
print(result["Payload"].read())
if result.get("FunctionError"):
    raise RuntimeError("Lambda check failed")
config=s3.get_bucket_notification_configuration(Bucket=bucket)
config.pop("ResponseMetadata",None)
targets=config.setdefault("LambdaFunctionConfigurations",[])
target={"Id":name,"LambdaFunctionArn":f["FunctionArn"],"Events":["s3:ObjectCreated:*","s3:ObjectRemoved:*"],
        "Filter":{"Key":{"FilterRules":[{"Name":"prefix","Value":src}]}}}
if not any(t["Id"]==name for t in targets):
    targets.append(target)
    s3.put_bucket_notification_configuration(Bucket=bucket,NotificationConfiguration=config)
print("Ready",src)
