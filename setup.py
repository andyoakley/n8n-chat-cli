"""Setup configuration for n8n CLI Chat."""

from setuptools import setup, find_packages


with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()


setup(
    name="n8n-cli-chat",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A command-line client to chat with n8n AI agents via webhooks",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/n8n-cli-chat",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Communications :: Chat",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.28.0",
        "colorama>=0.4.6",
        "python-dotenv>=0.21.0",
        "prompt_toolkit>=3.0.0",
        "yaspin>=2.3.0",
    ],
    entry_points={
        "console_scripts": [
            "n8n-chat=n8n_cli_chat.main:main",
        ],
    },
)
