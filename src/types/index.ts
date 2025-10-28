export interface FileAttachment {
  id: string;
  name: string;
  type: 'image' | 'audio' | 'file';
  url: string;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: number;
  attachments?: FileAttachment[];
}

export interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: number;
  updatedAt: number;
}

export interface ChatResponse {
  message: string;
  metadata?: {
    sources?: string[];
    query_used?: boolean;
  };
}
