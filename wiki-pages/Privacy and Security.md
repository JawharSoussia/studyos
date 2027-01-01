# Privacy and Security

## Course documents and local storage

The intended workflow stores source PDFs, processed text, and the Chroma vector
index locally. The default `.gitignore` excludes local environment secrets,
course data, Chroma data, and MLflow output. Check `git status` before pushing;
never assume a file is safe to publish just because the application runs
locally.

Only use course materials that you are authorized to process. Do not publish
course PDFs, extracted passages, vector databases, generated answers that
reproduce protected content, or screenshots containing private material
without permission.

## API keys and hosted models

- Keep `.env` local and out of Git.
- `.env.example` contains variable names and defaults, not real keys.
- Never put secrets in wiki pages, issue reports, logs, screen recordings, or
  screenshots.
- OpenAI and Mistral may incur charges; check pricing and quotas before use.
- When using a hosted provider, the question and retrieved course context are
  sent to that provider for inference. Use local Ollama if that transfer is not
  acceptable.

## Local services

The API and Streamlit development server are intended for local development by
default. Do not expose them to an untrusted network without adding appropriate
authentication, access controls, and deployment hardening.

The Docker image runs the application as a non-root user. This does not replace
review of host security, network exposure, key storage, or data permissions.

## Public repository checklist

Before making the repository or wiki public:

1. Review current and historical Git content for secrets.
2. Review PDF rights, privacy, generated outputs, and screenshots.
3. Verify `.env`, `data/`, `mlruns/`, and model artifacts are not unintentionally
   included.
4. Review deployment settings and remove any private host information.
5. Rotate any credential that may have been exposed.
