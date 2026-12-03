import os

cli_dir = r"C:\Codes\OpenJarvis\hermes_cli"
if os.path.exists(cli_dir):
    print("Contents:", os.listdir(cli_dir))
else:
    print("Directory not found:", cli_dir)

tests_dir = r"C:\Codes\OpenJarvis\tests\hermes_cli"
if os.path.exists(tests_dir):
    print("Tests contents:", os.listdir(tests_dir))
else:
    print("Tests dir not found:", tests_dir)