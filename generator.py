import pandas as pd
import numpy as np

# Define number of samples
num_samples = 10

# Create a dictionary of sample data
sample_data = {
    'usb_connects': np.random.randint(0, 3, size=num_samples),
    'usb_disconnects': np.random.randint(0, 3, size=num_samples),
    'emails_sent': np.random.randint(0, 50, size=num_samples),
    'total_email_size': np.random.randint(1e6, 25e6, size=num_samples),  # in bytes
    'total_attachments': np.random.randint(0, 10, size=num_samples),
    'number_of_pc': np.random.randint(1, 25, size=num_samples),
    'amount_of_file': np.random.randint(1, 25, size=num_samples),
    'copy': np.random.randint(0, 10, size=num_samples),
    'delete': np.random.randint(0, 10, size=num_samples),
    'open': np.random.randint(0, 10, size=num_samples),
    'write': np.random.randint(0, 10, size=num_samples),
    'http_num_of_pc': np.random.randint(10, 100, size=num_samples),
    'no_of_urls': np.random.randint(10, 100, size=num_samples),
    'http_activity': np.random.randint(1, 5, size=num_samples),
    'application/json': np.random.randint(0, 25, size=num_samples),
    'image/jpeg': np.random.randint(0, 25, size=num_samples),
    'text/html': np.random.randint(0, 25, size=num_samples),
    'text/plain': np.random.randint(0, 25, size=num_samples),
    'logon_num_of_pc': np.random.randint(1, 5, size=num_samples),
    'logon_activity': np.random.randint(1, 5, size=num_samples),
    'Logoff': np.random.randint(0, 2, size=num_samples),
    'Logon': np.random.randint(0, 2, size=num_samples),
}

# Create a DataFrame
sample_df = pd.DataFrame(sample_data)

# Save to CSV
sample_df.to_csv("sample_test.csv", index=False)

print("✅ sample_test.csv created with", num_samples, "records.")
