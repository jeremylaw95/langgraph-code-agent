# Agentic Spec-to-Code Exercise

## 💡 Overview

Create a program that uses an LLM-powered [agent](https://www.anthropic.com/engineering/building-effective-agents#agents) to generate a software package from a given plain-language description. The agent should make its own decisions about planning and execution to achieve the stated goal.

Generated outputs should include specification(s), code, tests, documentation, and any necessary package metadata (e.g., `package.json`, `pyproject.toml`, etc).

*We expect this exercise to take ~4-6 hours.*

## ✅ What we're looking for

1. **Language & form factor**: You may use any language or framework
2. **Spec-Driven Development**: Unlike Claude Code or Codex, your agent should have a focus on Spec-Driven Development. The code that your agent generates should be generated from a spec. A minimal spec could be a Markdown file, the format is up to you.
3. **Agent behaviour**: Your agent must
  - accept a plain-language description of a software package,
  - autonomously plan the work to build this package,
  - execute an action-feedback loop around the the original or modified plan,
  - stop when it delivered a specification-driven package with tests
4. **Tools**: Build whatever tools you believe make the agent most successful at achieving its goals *(e.g., file operations, test runner, formatter, linter)*. The exact choices are up to you.
5. **Quality bar:** There is no requirement that the code your agent generates always fully works. Your program should be well-structured and have a sensible failure strategy if the LLM’s output is imperfect.
6. **README:** Include a `README.md` that explains:
  - Instructions for how to run your program
  - Your rationale & design decisions *(why these tools/this approach)*
  - Your development methodology *(how you built it, which agents/LLMs you used, how you worked with them)*
  - Any interesting observations from your experience working on the exercise *(e.g., prompt patterns, failure modes)*
  - Answer the following questions:
    - Is there anything you would do differently if you were to start again?
    - What are some ways you would consider improving your solution?
    - If you had one more hour to work on this, what would you do?
7. **Repository:** Implement your exercise in this repository, including everything we need to run it.

## 🔑 LLM Access

You should have been given an API Token that will grant you access to our LLM proxy. Using this, you can use most OpenAI and Anthropic models both for building your program, and for testing it.

In order to use this token, you'll need to use the base URL of `https://llms.tessl.io` instead of the default OpenAI/Anthropic API.

Your token gives you a healthy budget to play with. Have fun! 🤩 If you run out of budget, drop us an email.

## In your exercise

Set the following environment variables in your application, and the OpenAI and Anthropic SDKs will pick them up:

```bash
export OPENAI_BASE_URL="https://llms.tessl.io"
export OPENAI_API_KEY="[your api token here]"
export ANTHROPIC_BASE_URL="https://llms.tessl.io"
export ANTHROPIC_API_KEY="[your api token here]"
```

We prefix all model names with `evals-openai/` or `evals-anthropic/` appropriately. So when selecting the model to use, you'll need to add those prefixes. For example:

- to use `o4-mini`, set model to `evals-openai/o4-mini`
- to use `claude-3-7-sonnet-latest`, set model to `evals-anthropic/claude-3-7-sonnet-latest`

## In Claude Code

To use your key with Claude Code while developing your exercise, simply add the following to your `~/.claude/settings.json` file, replacing `YOUR-KEY-HERE` with the key we provided to you:

```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "YOUR-KEY-HERE",
    "ANTHROPIC_BASE_URL": "https://llms.tessl.io",
    "ANTHROPIC_MODEL": "evals-anthropic/claude-sonnet-4-20250514",
    "ANTHROPIC_SMALL_FAST_MODEL": "evals-anthropic/claude-3-5-haiku-20241022"
  }
}
```


## 📥 Example inputs

[This is a great repository](https://github.com/Aider-AI/polyglot-benchmark) that contains many kinds of inputs you could give an agentic program like this. Find an exercise, then navigate to the `.docs/instructions.md` file for that exercise. You can use these examples to test your agent, if you like.

## ⚖️ How we score candidates

We score candidates according to the following rubric, in addition to general comments & feedback.

1. Conformance to the brief
2. Documentation & explanation of rationale
3. The approach to solving the problem
4. The engineering craft & code structure / factoring
5. The approach to handling errors & unhappy paths
6. The approach to testing & validation

## 🛟 Help

Got questions? These instructions are not intended to trip you up! Reply to the email that linked you to this repository and we’ll get back to you as soon as possible.

## 📚 Further Reading

- [Why Code Alone Isn’t Enough: The Case for Code Specification (Spec-Driven Development)](https://ainativedev.io/news/from-code-centric-to-spec-centric)
