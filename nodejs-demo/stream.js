// stream.js
const { OpenAI } = require('openai');
require('dotenv').config();

const client = new OpenAI({
  apiKey: process.env.API_KEY,
  baseURL: process.env.BASE_URL || 'https://api.deepseek.com',
});

async function streamChat(message) {
  console.log('👤 用户：' + message);
  process.stdout.write('🤖 AI：');

  const stream = await client.chat.completions.create({
    model: process.env.MODEL || 'deepseek-chat',
    messages: [{ role: 'user', content: message }],
    stream: true,   // 开启流式输出
  });

  for await (const chunk of stream) {
    const content = chunk.choices[0]?.delta?.content || '';
    process.stdout.write(content);  // 实时逐字打印
  }

  process.stdout.write('\n');
}

streamChat('用 100 字解释什么是大型语言模型').catch(console.error);