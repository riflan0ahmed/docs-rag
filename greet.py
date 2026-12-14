import argparse

# 1. Create the parser
parser = argparse.ArgumentParser(description="Greet someone by name")

# 2. Tell it which arguments to expect
parser.add_argument("name", help="who to greet")
parser.add_argument("greeting", help="what to say, in quotes if it has spaces")

# 3. Read the command line
args = parser.parse_args()

# 4. Use the values by name
print(f"{args.greeting}, {args.name}")
