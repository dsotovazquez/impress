BUCKET="xs-tf-euw1-saga-training-artifacts-df-dev"

# Download the current bucket policy.
aws s3api get-bucket-policy \
  --bucket "$BUCKET" \
  --query Policy \
  --output text > /tmp/impress-brar-policy-current.json

# Add or replace the statement for this report.
jq '
  .Statement = (
    [.Statement[] |
      select(.Sid != "AllowPublicReadImpressBrarReport")
    ] + [{
      "Sid": "AllowPublicReadImpressBrarReport",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::xs-tf-euw1-saga-training-artifacts-df-dev/artifacts/reports/data_understanding/impress-brar/impress-brar_report.html"
    }]
  )
' /tmp/impress-brar-policy-current.json \
  > /tmp/impress-brar-policy-updated.json

cat /tmp/impress-brar-policy-updated.json

aws s3api put-bucket-policy \
  --bucket "$BUCKET" \
  --policy file:///tmp/impress-brar-policy-updated.json

curl -I "https://$BUCKET.s3.eu-west-1.amazonaws.com/artifacts/reports/data_understanding/impress-brar/impress-brar_report.html"
