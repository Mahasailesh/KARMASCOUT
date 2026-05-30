"use client"

import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import { createClient } from './supabase' // Assuming supabase client is in './supabase.ts'

interface WebSocketMessage {
  type: string
  content?: any
  timestamp?: string
  user_id?: string
  id?: string
  users?: string[] // Added for presence_update
  data?: any // Added for notification
}

interface PresenceUser {
  user_id: string
  online: boolean
  last_seen?: string
}

interface ChatMessage {
  id: string
  user_id: string
  content: string
  timestamp: string
}

interface Notification {
  type: string
  message: string
  data?: any
  timestamp: string
}

interface WebSocketContextType {
  isConnected: boolean
  onlineUsers: PresenceUser[]
  chatMessages: ChatMessage[]
  notifications: Notification[]
  typingUsers: string[]
  sendMessage: (content: string) => void
  sendNotification: (notification: Notification) => void
  startTyping: () => void
  stopTyping: () => void
}

const WebSocketContext = createContext<WebSocketContextType | null>(null)

export function WebSocketProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState({
    isConnected: false,
    onlineUsers: [] as PresenceUser[],
    chatMessages: [] as ChatMessage[],
    notifications: [] as Notification[],
    typingUsers: [] as string[]
  })

  const [socket, setSocket] = useState<WebSocket | null>(null)
  const [user, setUser] = useState<any>(null) // Supabase user type can be more specific if needed
  const supabase = createClient()

  // Fetch user on component mount
  useEffect(() => {
    supabase.auth.getUser().then(({ data: { user } }) => {
      setUser(user)
    })
  }, [supabase]) // Depend on supabase to ensure it's stable

  useEffect(() => {
    if (!user) return

    const connectWebSocket = () => {
      try {
        const wsUrl = `${process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'}/ws`
        const ws = new WebSocket(wsUrl)

        ws.onopen = () => {
          console.log('WebSocket connected')
          setState(prev => ({ ...prev, isConnected: true }))

          // Send authentication
          ws.send(JSON.stringify({
            type: 'authenticate',
            user_id: user.id,
            // token: (user as any).session_token // Token might not be needed or handled differently by backend
          }))
        }

        ws.onmessage = (event) => {
          const message: WebSocketMessage = JSON.parse(event.data)

          switch (message.type) {
            case 'presence_update':
              handlePresenceUpdate(message)
              break
            case 'chat_message':
              handleChatMessage(message)
              break
            case 'notification':
              handleNotification(message)
              break
            case 'typing_start':
              handleTypingStart(message)
              break
            case 'typing_stop':
              handleTypingStop(message)
              break
            default:
              console.warn('Unknown WebSocket message type:', message.type)
          }
        }

        ws.onclose = () => {
          console.log('WebSocket disconnected')
          setState(prev => ({ ...prev, isConnected: false }))

          // Try to reconnect after 5 seconds
          setTimeout(connectWebSocket, 5000)
        }

        ws.onerror = (error) => {
          console.error('WebSocket error:', error)
        }

        setSocket(ws)
      } catch (error) {
        console.error('WebSocket connection failed:', error)
      }
    }

    connectWebSocket()

    return () => {
      if (socket) {
        socket.close()
      }
    }
  }, [user, socket]) // Added socket to dependencies for cleanup, though it's set within the effect

  const handlePresenceUpdate = (message: WebSocketMessage) => {
    const users = message.users || []
    setState(prev => ({
      ...prev,
      onlineUsers: users.map((user_id: string) => ({
        user_id,
        online: true,
        last_seen: message.timestamp
      }))
    }))
  }

  const handleChatMessage = (message: WebSocketMessage) => {
    // Ensure message has required ChatMessage properties
    if (message.id && message.user_id && message.content && message.timestamp) {
      setState(prev => ({
        ...prev,
        chatMessages: [...prev.chatMessages, message as ChatMessage]
      }))
    } else {
      console.warn('Received malformed chat message:', message)
    }
  }

  const handleNotification = (message: WebSocketMessage) => {
    setState(prev => ({
      ...prev,
      notifications: [...prev.notifications, {
        type: message.type,
        message: message.content || '',
        data: message.data || {},
        timestamp: message.timestamp || new Date().toISOString()
      }]
    }))
  }

  const handleTypingStart = (message: WebSocketMessage) => {
    if (!message.user_id) return
    setState(prev => ({
      ...prev,
      // Use Set to ensure unique typing users
      typingUsers: Array.from(new Set([...prev.typingUsers, message.user_id]))
    }))
  }

  const handleTypingStop = (message: WebSocketMessage) => {
    setState(prev => ({
      ...prev,
      typingUsers: prev.typingUsers.filter(id => id !== message.user_id)
    }))
  }

  const sendMessage = (content: string) => {
    if (!socket || !user) return

    const message = {
      type: 'chat_message',
      content,
      user_id: user.id,
      timestamp: new Date().toISOString()
    }

    socket.send(JSON.stringify(message))
  }

  const sendNotification = (notification: Notification) => {
    // This would typically be sent to the server to broadcast
    console.log('Sending notification:', notification)
    // If you want to send it via WebSocket, you'd do:
    // if (socket && user) {
    //   socket.send(JSON.stringify({
    //     type: 'notification',
    //     ...notification,
    //     user_id: user.id,
    //     timestamp: notification.timestamp || new Date().toISOString()
    //   }));
    // }
  }

  const startTyping = () => {
    if (!socket || !user) return

    const message = {
      type: 'typing_start',
      user_id: user.id,
      timestamp: new Date().toISOString()
    }

    socket.send(JSON.stringify(message))
  }

  const stopTyping = () => {
    if (!socket || !user) return

    const message = {
      type: 'typing_stop',
      user_id: user.id,
      timestamp: new Date().toISOString()
    }

    socket.send(JSON.stringify(message))
  }

  const value: WebSocketContextType = {
    ...state,
    sendMessage,
    sendNotification,
    startTyping,
    stopTyping
  }

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  )
}

export function useWebSocket() {
  const context = useContext(WebSocketContext)
  if (!context) {
    throw new Error('useWebSocket must be used within WebSocketProvider')
  }
  return context
}

// WebSocket hooks for specific features
export function useChat() {
  const ws = useWebSocket()

  return {
    messages: ws.chatMessages,
    sendMessage: ws.sendMessage,
    startTyping: ws.startTyping,
    stopTyping: ws.stopTyping,
    isTyping: ws.typingUsers.length > 0 // Indicates if anyone is typing
  }
}

export function useNotifications() {
  const { notifications } = useWebSocket()

  return {
    notifications,
    // Add methods to clear notifications, etc.
  }
}

export function usePresence() {
  const { onlineUsers } = useWebSocket()

  return {
    onlineUsers,
    // Add methods to get user status, etc.
  }
}

// Custom hook for WebSocket connection status
export function useWebSocketConnection() {
  const { isConnected } = useWebSocket()

  return {
    isConnected,
    // Add methods to check connection status
  }
}