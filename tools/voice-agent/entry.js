/* Sarvam Voice Agents SDK 0.0.42 (MIT, Copyright (c) 2024 Sarvam AI), bundled for Apna Circuit. The one-time address comes from our own server, so no key is ever in the browser. */
import { ConversationAgent, BrowserAudioInterface, InteractionType } from '@sarvam/voice-agents-sdk/browser';
import { SocketManager } from './node_modules/@sarvam/voice-agents-sdk/dist/modules/socket-manager.js';
export async function talkLive({ address, who, language, variables, onText, onSpeech, onStart, onEnd }) {
  SocketManager.prototype.getSignedUrl = async function () { return { signedUrl: this.modifySignedUrlString(this.addUserIdentifierParamsToString(address.url)), referenceId: address.reference_id }; };
  const a = new ConversationAgent({ apiKey: '', platform: 'browser', audioInterface: new BrowserAudioInterface(), config: { user_identifier_type: 'custom', user_identifier: who, org_id: address.org, workspace_id: address.workspace, app_id: address.app, ...(address.version && { version: address.version }), interaction_type: InteractionType.CALL, input_sample_rate: 16000, output_sample_rate: 16000, initial_language_name: language, agent_variables: variables },
    textCallback: async m => onText?.(m.text), transcriptCallback: async m => onSpeech?.(m), startCallback: async () => onStart?.(), endCallback: async () => onEnd?.() });
  await a.start(); return { stop: () => a.stop(), ready: s => a.waitForConnect(s), on: () => a.isConnected() && ['connected', 'listening', 'speaking'].includes(a.getState()) };      // on: really joined, not only trying
}
