import { useState, useCallback } from 'react';
import { Message, Conversation, FileAttachment } from '../types';
import { sendMessage } from '../services/api';

export function useChat() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const currentConversation = conversations.find(c => c.id === currentConversationId);

  const createNewConversation = useCallback(() => {
    const newConversation: Conversation = {
      id: Date.now().toString(),
      title: 'New Conversation',
      messages: [],
      createdAt: Date.now(),
      updatedAt: Date.now(),
    };
    setConversations(prev => [newConversation, ...prev]);
    setCurrentConversationId(newConversation.id);
    return newConversation.id;
  }, []);

  const updateConversationTitle = useCallback((conversationId: string, firstMessage: string) => {
    const title = firstMessage.slice(0, 50) + (firstMessage.length > 50 ? '...' : '');
    setConversations(prev =>
      prev.map(conv =>
        conv.id === conversationId ? { ...conv, title } : conv
      )
    );
  }, []);

  const addMessage = useCallback((conversationId: string, message: Message) => {
    setConversations(prev =>
      prev.map(conv =>
        conv.id === conversationId
          ? {
              ...conv,
              messages: [...conv.messages, message],
              updatedAt: Date.now(),
            }
          : conv
      )
    );
  }, []);

  const handleSendMessage = useCallback(async (content: string, attachments?: any[]) => {
    if (!content.trim() && (!attachments || attachments.length === 0)) return;

    let convId = currentConversationId;
    if (!convId) {
      convId = createNewConversation();
    }

    const processedAttachments: FileAttachment[] | undefined = attachments?.map(att => ({
      id: att.id,
      name: att.name,
      type: att.type,
      url: att.url,
    }));

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: content || '[Sent attachments]',
      timestamp: Date.now(),
      attachments: processedAttachments,
    };

    addMessage(convId, userMessage);

    const conversation = conversations.find(c => c.id === convId);
    if (conversation && conversation.messages.length === 0) {
      updateConversationTitle(convId, content || 'Image/Audio message');
    }

    setIsLoading(true);

    try {
      const history = (conversation?.messages || []).map(m => ({
        role: m.role,
        content: m.content,
      }));

      let messageToSend = content;
      if (attachments && attachments.length > 0) {
        const attachmentDescriptions = attachments.map(att =>
          `[Attached ${att.type}: ${att.name}]`
        ).join('\n');
        messageToSend = content ? `${content}\n\n${attachmentDescriptions}` : attachmentDescriptions;
      }

      const response = await sendMessage(messageToSend, history);

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.message,
        timestamp: Date.now(),
      };

      addMessage(convId, assistantMessage);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: Date.now(),
      };
      addMessage(convId, errorMessage);
    } finally {
      setIsLoading(false);
    }
  }, [currentConversationId, conversations, createNewConversation, addMessage, updateConversationTitle]);

  const deleteConversation = useCallback((id: string) => {
    setConversations(prev => prev.filter(conv => conv.id !== id));
    if (currentConversationId === id) {
      setCurrentConversationId(null);
    }
  }, [currentConversationId]);

  const selectConversation = useCallback((id: string) => {
    setCurrentConversationId(id);
  }, []);

  const startNewChat = useCallback(() => {
    createNewConversation();
  }, [createNewConversation]);

  return {
    conversations,
    currentConversation,
    currentConversationId,
    isLoading,
    handleSendMessage,
    deleteConversation,
    selectConversation,
    startNewChat,
  };
}
