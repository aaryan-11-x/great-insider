# Contributing to Insight Shield

Thank you for your interest in contributing to Insight Shield! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Issues

Before creating an issue, please:

1. **Search existing issues** to avoid duplicates
2. **Use the issue templates** provided in the repository
3. **Provide detailed information** including:
   - Clear description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)
   - Screenshots or error messages if applicable

### Suggesting Enhancements

We welcome feature suggestions! Please:

1. **Check existing discussions** first
2. **Use the enhancement template** when creating issues
3. **Provide clear use cases** and benefits
4. **Consider implementation complexity** and impact

### Code Contributions

#### Getting Started

1. **Fork the repository**
2. **Clone your fork**:
   ```bash
   git clone https://github.com/yourusername/insight-shield.git
   cd insight-shield
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Set up the development environment** (see [Development Setup](#development-setup))

#### Development Setup

**Backend Setup:**
```bash
# Install Python dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Set up pre-commit hooks
pre-commit install

# Run tests
pytest
```

**Frontend Setup:**
```bash
cd client
npm install
npm run dev
```

#### Code Style

**Python:**
- Follow [PEP 8](https://pep8.org/) style guidelines
- Use [Black](https://black.readthedocs.io/) for code formatting
- Use [flake8](https://flake8.pycqa.org/) for linting
- Type hints are required for all functions
- Docstrings should follow [Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)

**TypeScript/React:**
- Follow [Airbnb TypeScript Style Guide](https://github.com/airbnb/typescript)
- Use [Prettier](https://prettier.io/) for code formatting
- Use [ESLint](https://eslint.org/) for linting
- Prefer functional components with hooks
- Use TypeScript strict mode

#### Testing

**Backend Testing:**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=va_tool --cov-report=html

# Run specific test file
pytest tests/test_analysis.py
```

**Frontend Testing:**
```bash
cd client
npm test
npm run test:coverage
```

#### Commit Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): description

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(api): add vulnerability clustering endpoint
fix(ui): resolve dashboard loading issue
docs(readme): update installation instructions
```

#### Pull Request Process

1. **Ensure your code passes all tests**:
   ```bash
   # Backend
   pytest
   flake8
   black --check .
   
   # Frontend
   cd client
   npm test
   npm run lint
   npm run type-check
   ```

2. **Update documentation** if needed

3. **Create a pull request**:
   - Use a clear, descriptive title
   - Reference related issues
   - Provide a detailed description
   - Include screenshots for UI changes

4. **Respond to feedback** promptly and constructively

## 🏗️ Project Structure

### Backend (`va_tool/`)

```
va_tool/
├── data/              # Data loading and enrichment
├── processing/        # Analysis and scoring logic
├── reporting/         # Report generation
└── utils/            # Utilities and helpers
```

### Frontend (`client/`)

```
client/src/
├── components/        # Reusable UI components
├── pages/            # Application pages
├── contexts/         # React contexts
├── hooks/            # Custom React hooks
└── integrations/     # External service integrations
```

### Database (`db_operations/`)

```
db_operations/
├── models/           # Database models
└── operations/       # CRUD operations
```

## 🧪 Testing Guidelines

### Backend Testing

- **Unit tests**: Test individual functions and methods
- **Integration tests**: Test API endpoints and database operations
- **Coverage**: Maintain at least 80% code coverage
- **Mocking**: Use mocks for external dependencies (APIs, databases)

### Frontend Testing

- **Component tests**: Test React components in isolation
- **Integration tests**: Test component interactions
- **E2E tests**: Test complete user workflows
- **Accessibility tests**: Ensure components are accessible

## 📝 Documentation

### Code Documentation

- **Python**: Use Google-style docstrings
- **TypeScript**: Use JSDoc comments
- **API**: Document all endpoints with examples
- **README**: Keep installation and usage instructions updated

### Documentation Types

- **API Documentation**: Auto-generated from code comments
- **User Guides**: Step-by-step instructions for end users
- **Developer Guides**: Technical documentation for contributors
- **Architecture Docs**: High-level system design and decisions

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Clear title** describing the issue
2. **Detailed description** of the problem
3. **Steps to reproduce** the issue
4. **Expected behavior** vs actual behavior
5. **Environment details**:
   - Operating system
   - Python version
   - Node.js version
   - Browser (for frontend issues)
6. **Error messages** or logs
7. **Screenshots** if applicable

## 💡 Feature Requests

When suggesting features:

1. **Check existing issues** first
2. **Describe the use case** and benefits
3. **Consider alternatives** and trade-offs
4. **Provide mockups** or examples if possible
5. **Consider implementation complexity**

## 🏷️ Release Process

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Changelog updated
- [ ] Version numbers updated
- [ ] Release notes prepared

## 🤔 Questions?

If you have questions about contributing:

1. **Check the documentation** first
2. **Search existing issues** and discussions
3. **Create a discussion** for general questions
4. **Create an issue** for specific problems

## 📜 Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please:

- Be respectful and constructive
- Focus on the issue, not the person
- Welcome newcomers and help them learn
- Respect different viewpoints and experiences

## 🙏 Recognition

Contributors will be recognized in:

- **CONTRIBUTORS.md** file
- **Release notes** for significant contributions
- **GitHub contributors** page

Thank you for contributing to Insight Shield! 🎉
