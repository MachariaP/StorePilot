# Putting StorePilot online

The plan follows the course: code on GitHub, API and database on Railway, uploaded files on
Amazon S3, website on Netlify. **Nothing here has been done yet.** Each service needs your own
account and may charge you; check current prices first. Work through the sections in order.

Never commit `.env` files or paste keys into chats. Enter them in each service's settings page.

## 1. GitHub

The code is already on GitHub. `.env`, the database, uploaded files and dependencies are ignored by Git.

- [ ] Decide whether the repository stays private. It should, if you plan to sell the code.

## 2. Amazon S3 for uploaded files

Railway's disk is wiped on every deploy, so uploaded pictures need S3 (or similar).

- [ ] Create a bucket. Keep ACLs disabled. Turn off only the two "block public access" settings that mention bucket **policies**.
- [ ] Add this bucket policy, with your bucket name. It lets anyone **read** files and nothing else:

```json
{
  "Version": "2012-10-17",
  "Statement": [{"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::YOUR-BUCKET/*"}]
}
```

- [ ] Create an IAM user for the site only, allowed `s3:GetObject`, `s3:PutObject` and `s3:DeleteObject` on `arn:aws:s3:::YOUR-BUCKET/*`. Do not give it full S3 access or console access.
- [ ] Create its access key. These settings go into Railway in section 3: `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_REGION_NAME`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`.
- [ ] Upload the default pictures (`default/default-user.jpg`, `vendor.jpg`, `category.jpg`, `product.jpg`) to the bucket.
