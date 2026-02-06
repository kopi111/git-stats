"""Setup script for git-stats."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="git-stats",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Analyze git repository statistics and generate reports",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/git-stats",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Version Control :: Git",
    ],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "git-stats=git_stats.cli:main",
        ],
    },
)
