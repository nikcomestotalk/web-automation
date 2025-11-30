# Contributing to Web Automation Framework

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to this project.

## Getting Started

1. **Fork the repository** on GitLab
2. **Clone your fork**:
   ```bash
   git clone https://gitlab.com/your-username/web-automation.git
   cd web-automation
   ```
3. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Setup

1. **Create a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Create your config**:
   ```bash
   cp config.example.json config.json
   # Edit config.json with your test configuration
   ```

## Making Changes

### Code Style

- Follow PEP 8 Python style guidelines
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and modular

### Testing

Before submitting your changes:

1. **Test locally**:
   ```bash
   python3 automation.py --config config.json
   ```

2. **Run in visible mode** for debugging:
   ```bash
   python3 automation.py --config config.json --visible
   ```

3. **Verify GitLab CI** passes (if you have access)

### Commit Messages

Write clear, descriptive commit messages:

- Use present tense ("Add feature" not "Added feature")
- First line should be a summary (50 characters or less)
- Add more detail in the body if needed

Example:
```
Add support for custom timeout per step

Allows users to specify timeout duration for individual steps
in the configuration file, overriding the default timeout.
```

## Submitting Changes

1. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create a Merge Request**:
   - Go to the repository on GitLab
   - Click "Merge requests" → "New merge request"
   - Select your branch
   - Fill in the description:
     - What changes you made
     - Why you made them
     - How to test the changes
   - Link any related issues

3. **Wait for review**:
   - Address any feedback
   - Make requested changes
   - Push updates to your branch

## What to Contribute

We welcome contributions of all kinds:

### Code Improvements
- Bug fixes
- New features
- Performance optimizations
- Code refactoring

### Documentation
- README improvements
- Code comments
- Tutorial guides
- Example configurations

### Testing
- New test examples
- Test improvements
- Edge case handling

### Examples
- New test flow examples
- Integration examples
- Use case demonstrations

## Reporting Issues

If you find a bug or have a feature request:

1. **Check existing issues** to avoid duplicates
2. **Create a new issue** with:
   - Clear title
   - Description of the problem/feature
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different viewpoints and experiences

## Questions?

Feel free to:
- Open an issue for questions
- Ask in merge request comments
- Check existing documentation

Thank you for contributing! 🎉

