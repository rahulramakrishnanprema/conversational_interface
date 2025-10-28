import { ChatResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const sendMessage = async (
  message: string,
  conversationHistory: Array<{ role: string; content: string }>
): Promise<ChatResponse> => {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      message,
      history: conversationHistory,
    }),
  });

  if (!response.ok) {
    throw new Error('Failed to send message');
  }

  return response.json();
};

export const clearConversation = async (): Promise<void> => {
  const response = await fetch(`${API_BASE_URL}/api/clear`, {
    method: 'POST',
  });

  if (!response.ok) {
    throw new Error('Failed to clear conversation');
  }
};
