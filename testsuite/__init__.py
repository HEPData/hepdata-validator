import os


def expected_submission_output(directory):
    """Expected file list for the TestHEPSubmission directory or archive."""
    submission = os.path.join(directory, 'submission.yaml')
    output = f'\t {submission} is valid HEPData submission YAML.\n'
    for i in range(1, 9):
        data_file = os.path.join(directory, f'data{i}.yaml')
        output += f'\t {data_file} is valid HEPData data YAML.\n'
    return output
