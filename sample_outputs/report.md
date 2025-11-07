# Dependency Upgrade Report

## Input requirements
~~~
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
| requests | 2.18.4 | 2.31.0 | minor/patch upgrade |
| Flask | 0.12.2 | 0.12.4 | minor/patch upgrade |
| Django | 2.0 | 2.2.28 | major-release-only (breaking) |
| urllib3 | 1.22 | 1.26.16 | minor/patch upgrade |
| PyYAML | 3.12 | 5.4.1 | minor/patch upgrade |
| numpy | 1.15.0 | 1.15.4 | minor/patch upgrade |
| pandas | 0.22.0 | 0.22.0 | no change |
| pytest | 3.3.0 | 3.11.2 | minor/patch upgrade |

## Audit Logs
~~~
=== pip-audit output ===
[INFO] No known vulnerabilities found (sample output)

=== safety output ===
No known security issues found (sample output)

=== pip list --outdated ===
Package    Version Latest   Type
requests   2.18.4  2.31.0   wheel
Flask      0.12.2  0.12.4   wheel
urllib3    1.22    1.26.16  wheel
PyYAML     3.12    5.4.1    wheel
numpy      1.15.0  1.15.4   wheel
pytest     3.3.0   3.11.2   wheel
~~~
