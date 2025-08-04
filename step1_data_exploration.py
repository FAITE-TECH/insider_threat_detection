import pandas as pd

device_df = pd.read_csv('device.csv')
email_df = pd.read_csv('email.csv')
file_df = pd.read_csv('file.csv')
http_df = pd.read_csv('http.csv')
logon_df = pd.read_csv('logon.csv')

with open('malicious_users.txt') as f:
    malicious_users = [line.strip() for line in f.readlines()]

import json
with open('users.json') as f:
    user_info = json.load(f)

print("Loaded all files successfully.")

print(device_df.head())
print(device_df.info())
print(device_df['user'].nunique())
print(device_df['activity'].value_counts())


import seaborn as sns 
import matplotlib.pyplot as plt

sns.countplot(data=device_df, x = 'activity')
plt.title("USB Activities (Connect/Disconnect)")
plt.show()

print(email_df.head())
print(email_df.info())
print(email_df['user'].nunique())
print(email_df['activity'].value_counts())


import seaborn as sns 
import matplotlib.pyplot as plt

sns.countplot(data=email_df, x = 'activity')
plt.title("Email Activities (Send/Received)")
plt.show()

print(file_df.head())
print(file_df.info())
print(file_df['user'].nunique())
print(file_df['activity'].value_counts())


import seaborn as sns 
import matplotlib.pyplot as plt

sns.countplot(data=file_df, x = 'activity')
plt.title("file Activities (Open, Delete, Copy, Write)")
plt.show()

print(http_df.head())
print(http_df.info())
print(http_df['user'].nunique())
print(http_df['activity'].value_counts())


import seaborn as sns 
import matplotlib.pyplot as plt

sns.countplot(data=http_df, x = 'activity')
plt.title("http Activities (GET)")
plt.show()


print(logon_df.head())
print(logon_df.info())
print(logon_df['user'].nunique())
print(logon_df['activity'].value_counts())


import seaborn as sns 
import matplotlib.pyplot as plt

sns.countplot(data=logon_df, x = 'activity')
plt.title("http Activities (Logon, Logoff)")
plt.show()
