const { OpenAI } = require('openai');
require('dotenv').config();

// openai SDK 同时兼容豆包、DeepSeek、通义千问等 OpenAI 协议接口
const client = new OpenAI({
  apiKey: process.env.API_KEY,
  baseURL: process.env.BASE_URL || 'https://api.deepseek.com',
});

async function main() {
  const response = await client.chat.completions.create({
    model: process.env.MODEL || 'deepseek-chat',
    messages: [
      { role: 'system', content: '你是一个乐于助人的AI助手，回答简洁有用。' },
      { role: 'user',   content: '用一句话介绍你自己。' },
    ],
  });

  console.log('🤖 AI 回复：', response.choices[0].message.content);
  console.log('📊 Token 用量：', response.usage);
}

main().catch(console.error);