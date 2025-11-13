# Contributing to AI Gateway Router

Thank you for your interest in contributing to AI Gateway Router! This document provides guidelines and instructions for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/Adaptive_model_Routing_engine.git`
3. Create a new branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Commit with clear messages
7. Push to your fork
8. Open a Pull Request

## Development Setup

See the [README.md](README.md) for detailed setup instructions.

Quick start:
```bash
./scripts/setup.sh
```

## Code Style

### Python (Backend)
- Follow PEP 8
- Use type hints
- Write docstrings for all functions
- Use meaningful variable names
- Keep functions focused and small

### TypeScript (Frontend)
- Follow standard TypeScript conventions
- Use functional components with hooks
- Write clear prop types
- Keep components focused

## Testing

Before submitting a PR:

1. **Backend Tests**:
   ```bash
   cd backend
   pytest tests/
   ```

2. **Frontend Tests**:
   ```bash
   cd frontend
   npm run test
   ```

3. **API Tests**:
   ```bash
   ./scripts/test_api.sh
   ```

## Pull Request Process

1. Update README.md with details of changes if needed
2. Update documentation for any API changes
3. Ensure all tests pass
4. Update the CHANGELOG.md
5. Request review from maintainers

## Code Review Process

- All PRs require at least one review
- Address review comments promptly
- Keep PRs focused on a single feature/fix
- Write clear PR descriptions

## Reporting Issues

When reporting issues, please include:

- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version, etc.)
- Relevant logs or error messages

## Feature Requests

We welcome feature requests! Please:

- Check if the feature already exists
- Clearly describe the use case
- Explain why it would benefit users
- Be open to discussion and alternatives

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
