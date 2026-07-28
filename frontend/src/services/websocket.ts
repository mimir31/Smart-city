import { useTrafficStore } from '../store/useTrafficStore';

const WS_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000/api/v1/ws';

export class TrafficWebSocketClient {
  private ws: WebSocket | null = null;
  private reconnectInterval = 2000;
  private maxReconnectInterval = 10000;
  private pingTimer: number | null = null;
  private isConnected = false;

  public connect(): void {
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return;
    }

    try {
      console.log(`Connecting to Traffic Telemetry WebSocket at ${WS_URL}...`);
      this.ws = new WebSocket(WS_URL);

      this.ws.onopen = () => {
        console.log('WebSocket connected successfully. Streaming real-time telemetry.');
        this.isConnected = true;
        this.reconnectInterval = 2000;
        this.startHeartbeat();
      };

      this.ws.onmessage = (event: MessageEvent) => {
        try {
          const payload = JSON.parse(event.data);

          if (payload.type === 'REALTIME_TRAFFIC_TELEMETRY' && payload.data) {
            const { vehicle_updates, signal_updates, emergency_alerts, congestion_updates } = payload.data;
            
            // Dispatch real-time telemetry updates to Zustand store
            useTrafficStore.getState().updateRealtimeTelemetry({
              vehicles: vehicle_updates || [],
              signals: signal_updates || [],
              emergencies: emergency_alerts || [],
              congestion: congestion_updates || {},
              timestamp: payload.timestamp || new Date().toISOString(),
            });
          }
        } catch (err) {
          // Non-JSON message or ping response
        }
      };

      this.ws.onclose = () => {
        console.warn('WebSocket connection closed. Attempting reconnect...');
        this.cleanup();
        this.scheduleReconnect();
      };

      this.ws.onerror = (error) => {
        console.warn('WebSocket connection error:', error);
        this.cleanup();
      };
    } catch (err) {
      console.error('Failed to instantiate WebSocket:', err);
      this.scheduleReconnect();
    }
  }

  public disconnect(): void {
    this.cleanup();
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  private startHeartbeat(): void {
    this.stopHeartbeat();
    this.pingTimer = window.setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.ws.send('ping');
      }
    }, 15000);
  }

  private stopHeartbeat(): void {
    if (this.pingTimer !== null) {
      clearInterval(this.pingTimer);
      this.pingTimer = null;
    }
  }

  private cleanup(): void {
    this.isConnected = false;
    this.stopHeartbeat();
  }

  private scheduleReconnect(): void {
    setTimeout(() => {
      this.reconnectInterval = Math.min(this.reconnectInterval * 1.5, this.maxReconnectInterval);
      this.connect();
    }, this.reconnectInterval);
  }
}

export const wsClient = new TrafficWebSocketClient();
