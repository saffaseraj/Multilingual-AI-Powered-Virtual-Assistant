# Multilingual-AI-Powered-Virtual-Assistant

Welcome to the Multilingual-AI-Powered-Virtual-Assistant repository! This project provides a scalable and private AI-powered virtual assistant that offers 24/7 customer care and it is entriely independent from its iterface, meaning that it could be implemented and integrated with the Telegram BotFather, WhatsApp API, WebChat module for websites or even embarked on the Asterisk and Centrex SIP business-phones. This is Powered by a state-of-the-art, locally-hosted Large Language Model (**Meta-Llama-3-8B-Instruct**), this virtual assistant can handle both text and voice requests, understand multiple languages, and provide accurate answers grounded in a customizable knowledge base.This solution is ideal for businesses and developers looking for an efficient, private, and zero-cost virtual assistant that runs entirely on their own hardware.

## Features
- **Locally-Hosted AI Core**: Utilizes a powerful, locally-run **Meta-Llama-3-8B-Instruct** model, ensuring complete data privacy and zero API costs.
- **Retrieval-Augmented Generation (RAG)**: Answers are grounded in a customizable knowledge base (`/data/knowledge_base_source`), significantly reducing hallucinations and providing factual, source-based responses.
- **Multilingual Support**: Automatically detects the user's language and responds accordingly, with a strong focus on languages like Russian, Chines, Persian and English
- **Text and Voice Interaction**: Seamlessly handles both text messages and voice notes through `openai-whisper` for transcription.
- **High Performance**: Leverages `llama-cpp-python` and NVIDIA CUDA for efficient, GPU-accelerated model inference.
- **Secure Configuration**: Sensitive data like API tokens are managed via a `.env` file and an encrypted configuration (`bot.conf`).

## Architecture Overview
The VA's intelligence is built on a modern, robust RAG architecture:
- **Large Language Model (LLM)**: `Meta-Llama-3-8B-Instruct` in GGUF format provides the core reasoning and language generation capabilities.
- **Vector Database**: `ChromaDB` runs as a standalone server, managing the vectorized knowledge base for fast and reliable semantic search.
- **LLM Engine**: `llama-cpp-python` is used for highly optimized inference of the quantized GGUF model on an NVIDIA GPU.
- **Interface**: A decoupled Telegram interface handles user interaction, making the core assistant portable to other platforms.

## System Requirements
This project requires a specific hardware and software stack to run effectively.

### Hardware
- **NVIDIA GPU** with at least **8 GB of VRAM** is required for running the **Llama 3** model.

### Software
- **Python 3.10+**
- **GitNVIDIA CUDA Toolkit**: Version `12.4` or **newer** is required to be compatible with modern C++ compilers.
- **C++ Compiler**:
    - On **Windows**: Visual Studio 2022 (with the "Desktop development with C++" workload).
    - On **Linux**: A modern `g++` compiler.
- **CMake**: Required for compiling `llama-cpp-python`.
- **Required Python libraries**: See `requirements.txt`

## Installation & Setup
Follow these steps carefully to set up the project environment.
### Clone the Repository
```bash
git clone https://github.com/saffaseraj/Multilingual-AI-Powered-Virtual-Assistant
cd Multilingual-AI-Powered-Virtual-Assistant
```
### Install System Dependencies
Before installing Python packages, you must install the necessary system-level tools for GPU compilation.
1. **C++ Compiler**:
        Install Visual Studio 2022 (Community Edition is free) and ensure the **"Desktop development with C++"** workload is selected during installation.
2. **CMake**: Download and install the latest version from the [CMake official website](https://cmake.org/download/ "CMake official website"). Ensure you add CMake to the system PATH during installation.
3. **NVIDIA CUDA Toolkit**: Download and install the latest stable version (12.4 or newer) from the [NVIDIA CUDA Toolkit website](https://developer.nvidia.com/cuda-downloads/ "NVIDIA CUDA Toolkit website"). After installation, **restart your system** and verify the installation by opening a new terminal and running `nvcc --version`.

### Set Up Python Environment
1. **Create a virtual environment**
```bash
python -m venv venv
```
2. **Activate the environment**
    1. On **Windows (PowerShell)**:
    ```bash
    .\venv\Scripts\Activate
    ```
    2. On **Linux**/**macOS**:
    ```bash
    source venv/bin/activate
    ```
3. **Install Python Dependencies with GPU Support**:
The `llama-cpp-python` library needs to be compiled with CUDA support. Run these commands in order:
    1. **On Windows (PowerShell)**: This command tells the installer to build with NVIDIA GPU support
    ```bash
    $env:CMAKE_ARGS = "-DGGML_CUDA=on"
    pip install --force-reinstall --no-cache-dir llama-cpp-python
    ```
    2. On **Linux**/**macOS**:
    ```bash
    CMAKE_ARGS="-DGGML_CUDA=on"
    pip install --force-reinstall --no-cache-dir llama-cpp-python
    ```
    This step will take several minutes as it compiles the library from source. After it completes successfully, install the rest of the dependencies:pip install -r requirements.txt
### Download the LLM Model
1. Create the directory for the model:
```bash
mkdir -p data/models
```
2. Download the recommended quantized Llama 3 model file from Hugging Face:
    - **Model**: `Meta-Llama-3-8B-Instruct.Q4_K_M.gguf` (Size: ~4.65 GB).
    - **Download Link**: [QuantFactory/Meta-Llama-3-8B-Instruct-GGUF](https://huggingface.co/QuantFactory/Meta-Llama-3-8B-Instruct-GGUF "Quantized Llama 3 model file from Hugging Face").
3. Place the downloaded `.gguf` file inside the `data/models/` directory.
### Configure Environment Variables (For Telegram Interface):
1. Create a `.env` file in the root directory of the project.
2. Add your **Telegram Bot API token** to it in the following format:
```bash
BOT_TOKEN = your-telegram-bot-token

# Example
BOT_TOKEN = 1234567890:ABCDE4EFG-hGi9vScO3jKl7MnO1pQRStU3V
```
## Running the Application 
The application now runs in a client/server model, which requires two separate terminals.
### Step 1: Start the ChromaDB Server
In your **first terminal**, navigate to the project root and run the following command. Keep this terminal open and running in the background:
```bash
chroma run --path data/vector_db
```
### Step 2: Ingest the Knowledge Base (One-time Setup)
In your **second terminal**, activate the virtual environment and run the ingestion script. This will read the files from `data/knowledge_base_source` and populate the vector database.
```bash
python ingest_knowledge.py
```
You only need to run this script once, or whenever you update the knowledge base files.
### Step 3: Run the Main Bot Application
Finally, in the second terminal, run the main application script. The bot will start, connect to the ChromaDB server, and begin listening for messages on your interface (in this case, Telegram Massenger)
```bashe
python main.py
```
The first time you run this, it may take a minute to load the Llama 3 model into your GPU's VRAM.
##Customization
- **Knowledge Base**: Modify the `.json` and `.txt` files in `data/knowledge_base_source/` to change the VA's knowledge and persona.
- **Bot Configuration**: Copy `config/bot.conf.example` to `config/bot.conf`, then adjust settings like the Whisper model size. `config/bot.conf`, `.env`, `config/encryption_key.key` and `logs/` are git-ignored and must never be committed.

## Author & Contact
This project was developed by **[Saffa SERAJ](https://www.linkedin.com/in/saffa-s-02794274/ "Saffa Seraj's LinkedIn Profile")**.

For questions, suggestions, or collaboration inquiries, feel free to reach out:

- on **LinkedIn**: https://www.linkedin.com/in/saffaseraj/
- **email**: [saffa.seraj@gmail.com](mailto:saffa.seraj@gmail.com "email him")

Contributions are welcome! Please fork this repository and create a pull request with your changes.
## License
This project is released under a dual-license model. Please choose the license that fits your use case.

### Open-Source License (AGPL-3.0)
For non-commercial use, academic research, personal projects, and contributions to the open-source community, this project is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**.

Under this license, you are free to use, modify, and distribute the software, provided that:

**You keep the original copyright and license notices intact**.

Any modifications you make and distribute, or any application you build that uses this software over a network, must also be released under the AGPL-3.0 license, making your source code available to its users.

The full text of this license can be found in the `LICENSE` file.

### Commercial License
If you wish to use this software in a proprietary, closed-source commercial product or service without the obligation to release your source code, you must obtain a Commercial License.

A commercial license grants you the flexibility to integrate this project into your commercial offerings while keeping your proprietary code private.

To inquire about obtaining a commercial license and discuss terms, please contact the author, **[Saffa SERAJ](https://www.linkedin.com/in/saffa-s-02794274/ "Saffa Seraj's LinkedIn Profile")**, via **[LinkedIn](https://www.linkedin.com/in/saffa-s-02794274/ "Saffa Seraj's LinkedIn Profile")** or **email**: [saffa.seraj@gmail.com](mailto:saffa.seraj@gmail.com "email him")