// chat.js
const readline = require('readline');
const { OpenAI } = require('openai');
require('dotenv').config();

const client = new OpenAI({
  apiKey: process.env.API_KEY,
  baseURL: process.env.BASE_URL || 'https://api.deepseek.com',
});

// 对话历史：每次请求都带上完整历史，AI 才能记住上下文
const history = [
  { role: 'system', content: '你是一个专业的 AI 编程助手，回答简洁有条理。' },
];

const rl = readline.createInterface({ input: process.stdin, output: process.stdout });

async function chat(userMessage) {
  history.push({ role: 'user', content: userMessage });

  let reply = '';
  process.stdout.write('🤖 AI：');

  const stream = await client.chat.completions.create({
    model: process.env.MODEL || 'deepseek-chat',
    messages: history,
    stream: true,
  });

  for await (const chunk of stream) {
    const content = chunk.choices[0]?.delta?.content || '';
    reply += content;
    process.stdout.write(content);
  }

  process.stdout.write('\n\n');
  history.push({ role: 'assistant', content: reply });
}

function ask() {
  rl.question('👤 你：', async (input) => {
    const text = input.trim();
    if (!text) { ask(); return; }
    if (text.toLowerCase() === 'exit') { console.log('👋 再见！'); rl.close(); return; }
    await chat(text).catch(console.error);
    ask();
  });
}

console.log('💬 多轮对话终端（输入 exit 退出）\n');
ask();
