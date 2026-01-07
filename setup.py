from setuptools import setup, find_packages

with open("README.md", "w", encoding="utf-8") as f:
    f.write("# David AI\n\n小説フレーズ蓄積&引用AIツール\n")

setup(
    name="david-ai",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click>=8.0.0",
        "requests>=2.31.0",
    ],
    entry_points={
        "console_scripts": [
            "david=david.cli:cli",
        ],
    },
    python_requires=">=3.8",
    author="David AI Project",
    description="小説フレーズ蓄積&引用AIツール",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
)
