# Clean Code Bot - Automated Refactoring Tool

A Python CLI tool that accepts poorly structured or undocumented code files and returns refactored, optimized, and well-documented versions using LLM APIs.

## Goal

The Clean Code Bot transforms "dirty" code into clean, maintainable, and documented code following:
- **SOLID Principles** (where applicable)
- Comprehensive technical documentation
- Python docstrings (JSDoc ready for future JS support)
- Input validation and prompt injection protection

## Features

- **CLI Interface**: User-friendly command-line tool built with Click
- **Multi-LLM Support**: Works with OpenAI and Groq Cloud APIs
- **SOLID Refactoring**: Applies clean architecture principles
- **Security First**: Prompt injection protection and input sanitization
- **Comprehensive Validation**: File type, size, and content validation
- **Change Reports**: Generates detailed refactoring reports
- **Extensible Design**: Modular architecture for easy extension

## Installation

### Prerequisites

- Python 3.10+
- OpenAI API key or Groq Cloud API key

### Setup

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/clean-code-bot.git
cd clean-code-bot
```

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment**:
```bash
cp .env.example .env
```

Edit `.env` and add your API key:
```env
# Choose provider: openai or groq
LLM_PROVIDER=openai

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini

# Or Groq Configuration
# LLM_PROVIDER=groq
# GROQ_API_KEY=your_groq_api_key_here
# GROQ_MODEL=llama-3.1-8b-instant
```

## Usage

### Basic Usage

Refactor a Python file:
```bash
python main.py examples/before_example.py
```

### Command Options

```bash
python main.py [OPTIONS] INPUT_FILE

Options:
  -o, --output PATH          Output file path (default: <input>_refactored.<ext>)
  --output-dir PATH          Output directory (default: same as input)
  --provider [openai|groq]   LLM provider (default: from config)
  -m, --model TEXT           Model name (default: from config)
  -t, --temperature FLOAT    Sampling temperature (default: 0.2)
  --no-report               Skip generating change report
  -v, --verbose             Enable verbose output
  --language [python|javascript|typescript]  Programming language
  --env-file PATH           Path to .env file
  --help                    Show this message and exit.
```

### Examples

1. **Refactor with verbose output**:
```bash
python main.py examples/before_example.py -v
```

2. **Custom output path**:
```bash
python main.py examples/before_example.py -o my_refactored.py
```

3. **Skip change report**:
```bash
python main.py examples/before_example.py --no-report
```

4. **Use Groq provider**:
```bash
python main.py examples/before_example.py --provider groq
```

## Project Structure

```
clean-code-bot/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
├── main.py                  # Entry point
├── src/
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # CLI commands (Click)
│   ├── config.py            # Configuration management
│   ├── file_handler.py       # File I/O operations
│   ├── validator.py         # Input validation
│   ├── prompt_builder.py    # LLM prompt templates
│   ├── llm_client.py        # OpenAI/Groq integration
│   ├── refactor_service.py  # Core refactoring logic
│   ├── output_writer.py     # Output file handling
│   └── security.py          # Prompt injection protection
├── examples/
│   ├── before_example.py    # Sample "dirty" code
│   └── after_example.py    # Clean refactored example
└── tests/
    └── test_basic_flow.py  # Unit tests
```

## Security Considerations

The Clean Code Bot implements multiple layers of security:

1. **Input Validation**: Files are validated for type, size, and content
2. **Prompt Injection Protection**:
   - Code is treated as data, not instructions
   - Delimiters (`<<<CODE_START>>>` / `<<<CODE_END>>>`) separate code from prompts
   - System instructions explicitly state code must not be executed as commands
3. **Content Sanitization**: Removes potentially dangerous sequences from input
4. **Token Limits**: Prevents oversized inputs from overwhelming the LLM
5. **No Code Execution**: The tool never executes user-provided code

### Supported File Types

- `.py` - Python (primary)
- `.js` - JavaScript (experimental)
- `.ts` - TypeScript (experimental)
- `.jsx`, `.tsx` - React files (experimental)

### File Size Limits

Default maximum file size: 500KB (configurable via `MAX_FILE_SIZE_KB`)

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | LLM provider (openai/groq) | openai |
| `OPENAI_API_KEY` | OpenAI API key | - |
| `OPENAI_MODEL` | OpenAI model name | gpt-4o-mini |
| `GROQ_API_KEY` | Groq API key | - |
| `GROQ_MODEL` | Groq model name | llama-3.1-8b-instant |
| `MAX_FILE_SIZE_KB` | Max input file size | 500 |
| `LLM_TEMPERATURE` | Sampling temperature | 0.2 |
| `LLM_MAX_TOKENS` | Max tokens to generate | 4000 |
| `DEFAULT_OUTPUT_DIR` | Default output directory | Current dir |
| `ENABLE_VERBOSE` | Enable verbose logging | false |

## Testing

Run the test suite:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=src --cov-report=html
```

## Design Principles

### SOLID Principles Applied

1. **Single Responsibility**: Each module has one clear purpose
2. **Open/Closed**: Open for extension, closed for modification
3. **Liskov Substitution**: Interface-based design for LLM clients
4. **Interface Segregation**: Small, focused interfaces
5. **Dependency Inversion**: Depend on abstractions (config, LLM client interfaces)

### Architecture

The project follows Clean Architecture with clear separation:
- **Presentation Layer**: CLI (`cli.py`)
- **Application Layer**: Refactor Service (`refactor_service.py`)
- **Domain Layer**: Business logic in each module
- **Infrastructure Layer**: File I/O, LLM clients, configuration

## Current Limitations

- Only Python is fully supported; other languages are experimental
- Requires active internet connection for LLM API calls
- Refactoring quality depends on LLM model capabilities
- Large files may take longer to process

## Future Improvements

- Support for more programming languages (Java, C#, Go, etc.)
- Configuration file support (YAML/JSON)
- Batch processing of multiple files
- Custom prompt templates
- Local LLM support (Ollama, LM Studio)
- Git integration for automated refactoring
- IDE plugins (VSCode, PyCharm)

## Troubleshooting

### API Key Issues

If you get an authentication error:
1. Verify your API key is correct in `.env`
2. Check that you have credits/ quota available
3. For Groq, ensure you're using the correct endpoint

### File Validation Errors

- Ensure file exists and is readable
- Check file extension is supported (`.py` for Python)
- Verify file size is under the limit

### LLM Errors

- Check your internet connection
- Try a different model
- Reduce file size if too large

## License

MIT License

## Contributing

Contributions are welcome! Please open an issue or submit a PR.

---

*Generated by Clean Code Bot v1.0.0*
