# Security Token Service (STS)

- Grants trusted users limited, temporary security credentials to access AWS resources
- Token valid for up to one hour (must be refreshed)
- Works almost like an IAM user's long-term access keys, except:
  - Short-term: lasts from a few minutes to several hours
  - Once expired, AWS rejects any API request made with them
  - Not stored with the user; generated on request
  - The user can request new ones when (or before) they expire, as long as they still have permission

![sts](./screenshots/sts.png)
