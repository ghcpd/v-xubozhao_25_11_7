# Dependency Upgrade Report
## Input requirements
~~~
# Sample outdated requirements for testing
requests==2.18.4
Flask==0.12.2
Django==2.0
urllib3==1.22
PyYAML==3.12
numpy==1.15.0
pandas==0.22.0
pytest==3.3.0
~~~
## Proposed dependency changes
| Package | Old | New | Note |
|---|---|---|---|
| requests | 2.18.4 | 2.32.5 | minor/patch upgrade |
| Flask | 0.12.2 | 0.12.5 | minor/patch upgrade |
| Django | 2.0 | 2.2.28 | minor/patch upgrade |
| urllib3 | 1.22 | 1.26.20 | minor/patch upgrade |
| PyYAML | 3.12 | 3.13 | minor/patch upgrade |
| numpy | 1.15.0 | 1.26.4 | minor/patch upgrade |
| pandas | 0.22.0 | 0.25.3 | minor/patch upgrade |
| pytest | 3.3.0 | 3.10.1 | minor/patch upgrade |

## Audit Logs
=== pip-audit output ===

No known vulnerabilities found

=== safety output ===


+===========================================================================================================================================================================================+


DEPRECATED: this command (`check`) has been DEPRECATED, and will be unsupported beyond 01 June 2024.


We highly encourage switching to the new `scan` command which is easier to use, more powerful, and can be set up to mimic the deprecated command if required.


+===========================================================================================================================================================================================+




+===========================================================================================================================================================================================+


DEPRECATED: this command (`check`) has been DEPRECATED, and will be unsupported beyond 01 June 2024.


We highly encourage switching to the new `scan` command which is easier to use, more powerful, and can be set up to mimic the deprecated command if required.


+===========================================================================================================================================================================================+




=== pip list --outdated ===
Package              Version Latest Type
-------------------- ------- ------ -----
cyclonedx-python-lib 9.1.0   11.5.0 wheel
safety-schemas       0.0.16  0.0.17 wheel

