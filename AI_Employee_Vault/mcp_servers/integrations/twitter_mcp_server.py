#!/usr/bin/env python3
"""
twitter_mcp_server.py - Twitter/X MCP Server

This MCP server provides Twitter/X integration for the AI Employee.
Post tweets, get analytics, and manage replies.

Uses Twitter API v2: https://developer.twitter.com/en/docs/twitter-api

Usage:
    python3 twitter_mcp_server.py --test

Configuration:
    1. Apply for Twitter Developer Account at: https://developer.twitter.com/
    2. Create a Project and App
    3. Get API Key, API Secret, Access Token, Access Token Secret
    4. Add to .claude/mcp.json
"""

import os
import sys
import json
import base64
import requests
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("MCP SDK not available, running in standalone mode")

# Twitter OAuth library
try:
    from requests_oauthlib import OAuth1Session
    OAUTH_AVAILABLE = True
except ImportError:
    OAUTH_AVAILABLE = False
    print("requests-oauthlib not installed. Install with: pip install requests-oauthlib")


class TwitterClient:
    """Twitter API v2 Client"""
    
    BASE_URL = "https://api.twitter.com/2"
    UPLOAD_URL = "https://upload.twitter.com/1.1"
    
    def __init__(self, api_key: str, api_secret: str, 
                 access_token: str, access_token_secret: str,
                 bearer_token: str = None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = access_token
        self.access_token_secret = access_token_secret
        self.bearer_token = bearer_token
        
        # OAuth 1.0a session
        self.oauth_session = None
        
        if OAUTH_AVAILABLE:
            self.oauth_session = OAuth1Session(
                api_key,
                client_secret=api_secret,
                resource_owner_key=access_token,
                resource_owner_secret=access_token_secret
            )
    
    def _make_request(self, endpoint: str, method: str = "GET", 
                     params: dict = None, json_data: dict = None,
                     use_oauth: bool = True) -> dict:
        """Make Twitter API request"""
        url = f"{self.BASE_URL}/{endpoint}"
        
        headers = {}
        
        if use_oauth and self.oauth_session:
            session = self.oauth_session
        else:
            session = requests.Session()
            if self.bearer_token:
                headers["Authorization"] = f"Bearer {self.bearer_token}"
        
        try:
            if method == "GET":
                response = session.get(url, params=params, headers=headers, timeout=30)
            elif method == "POST":
                response = session.post(url, params=params, json=json_data, headers=headers, timeout=30)
            elif method == "DELETE":
                response = session.delete(url, params=params, headers=headers, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            
            if response.status_code == 204:
                return {"success": True}
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Twitter API Error: {str(e)}")
    
    def _upload_media(self, media_url: str, media_type: str = "image") -> str:
        """Upload media to Twitter"""
        # Download media
        media_response = requests.get(media_url, timeout=30)
        media_response.raise_for_status()
        media_data = media_response.content
        
        # Step 1: INIT
        init_params = {
            "command": "INIT",
            "total_bytes": len(media_data),
            "media_type": media_type
        }
        
        init_response = self.oauth_session.post(
            f"{self.UPLOAD_URL}/media/upload.json",
            params=init_params
        )
        init_response.raise_for_status()
        media_id = init_response.json()["media_id"]
        
        # Step 2: APPEND
        segment_size = 5 * 1024 * 1024  # 5MB segments
        segment_index = 0
        
        for i in range(0, len(media_data), segment_size):
            segment = media_data[i:i + segment_size]
            
            files = {
                "media": (f"segment_{segment_index}", segment, "application/octet-stream")
            }
            
            append_params = {
                "command": "APPEND",
                "media_id": media_id,
                "segment_index": segment_index
            }
            
            append_response = self.oauth_session.post(
                f"{self.UPLOAD_URL}/media/upload.json",
                params=append_params,
                files=files
            )
            append_response.raise_for_status()
            segment_index += 1
        
        # Step 3: FINALIZE
        finalize_params = {
            "command": "FINALIZE",
            "media_id": media_id
        }
        
        finalize_response = self.oauth_session.post(
            f"{self.UPLOAD_URL}/media/upload.json",
            params=finalize_params
        )
        finalize_response.raise_for_status()
        
        return media_id
    
    def create_tweet(self, text: str, media_urls: list = None,
                    reply_settings: str = None, quote_tweet_id: str = None) -> dict:
        """Create a new tweet"""
        payload = {"text": text}
        
        if reply_settings:
            payload["reply_settings"] = reply_settings
        
        if quote_tweet_id:
            payload["quote_tweet_id"] = quote_tweet_id
        
        # Handle media attachments
        if media_urls:
            media_ids = []
            for url in media_urls:
                media_type = "image/jpeg"  # Default
                if "video" in url or ".mp4" in url:
                    media_type = "video/mp4"
                elif ".gif" in url:
                    media_type = "image/gif"
                
                try:
                    media_id = self._upload_media(url, media_type)
                    media_ids.append(media_id)
                except Exception as e:
                    print(f"Failed to upload media {url}: {e}")
            
            if media_ids:
                payload["media"] = {"media_ids": media_ids}
        
        result = self._make_request(
            "tweets",
            method="POST",
            json_data=payload
        )
        
        return {
            "id": result.get("data", {}).get("id"),
            "text": text,
            "status": "posted"
        }
    
    def create_thread(self, tweets: list) -> dict:
        """Create a thread of tweets"""
        if not tweets:
            return {"error": "No tweets provided"}
        
        posted_tweets = []
        previous_tweet_id = None
        
        for i, tweet_data in enumerate(tweets):
            payload = {"text": tweet_data.get("text", "")}
            
            if previous_tweet_id:
                payload["reply"] = {"in_reply_to_tweet_id": previous_tweet_id}
            
            result = self._make_request("tweets", method="POST", json_data=payload)
            
            if "data" in result:
                tweet_id = result["data"]["id"]
                posted_tweets.append(tweet_id)
                previous_tweet_id = tweet_id
        
        return {
            "tweet_ids": posted_tweets,
            "count": len(posted_tweets),
            "status": "thread_posted"
        }
    
    def get_tweets(self, username: str = None, max_results: int = 10,
                  since: str = None, until: str = None) -> list:
        """Get tweets from authenticated user or specified username"""
        # Get user ID
        if username:
            user_result = self._make_request(f"users/by/username/{username}")
            user_id = user_result.get("data", {}).get("id")
        else:
            # Get authenticated user
            user_result = self._make_request("users/me")
            user_id = user_result.get("data", {}).get("id")
        
        if not user_id:
            return []
        
        # Get tweets
        params = {
            "max_results": min(max_results, 100),
            "tweet.fields": "created_at,public_metrics,context_annotations,lang"
        }
        
        if since:
            params["start_time"] = since
        
        if until:
            params["end_time"] = until
        
        result = self._make_request(
            f"users/{user_id}/tweets",
            params=params
        )
        
        return result.get("data", [])
    
    def get_tweet(self, tweet_id: str) -> dict:
        """Get a specific tweet"""
        result = self._make_request(
            f"tweets/{tweet_id}",
            params={"tweet.fields": "created_at,public_metrics,author_id,lang"}
        )
        
        return result.get("data", {})
    
    def delete_tweet(self, tweet_id: str) -> bool:
        """Delete a tweet"""
        self._make_request(f"tweets/{tweet_id}", method="DELETE")
        return True
    
    def get_mentions(self, max_results: int = 10) -> list:
        """Get mentions of authenticated user"""
        # Get user ID
        user_result = self._make_request("users/me")
        user_id = user_result.get("data", {}).get("id")
        
        if not user_id:
            return []
        
        params = {
            "max_results": min(max_results, 100),
            "tweet.fields": "created_at,public_metrics,author_id,lang"
        }
        
        result = self._make_request(
            f"users/{user_id}/mentions",
            params=params
        )
        
        return result.get("data", [])
    
    def reply_to_tweet(self, tweet_id: str, text: str) -> dict:
        """Reply to a tweet"""
        payload = {
            "text": text,
            "reply": {"in_reply_to_tweet_id": tweet_id}
        }
        
        result = self._make_request("tweets", method="POST", json_data=payload)
        
        return {
            "id": result.get("data", {}).get("id"),
            "status": "replied"
        }
    
    def like_tweet(self, tweet_id: str) -> dict:
        """Like a tweet"""
        # Get authenticated user ID
        user_result = self._make_request("users/me")
        user_id = user_result.get("data", {}).get("id")
        
        result = self._make_request(
            f"users/{user_id}/likes",
            method="POST",
            json_data={"tweet_id": tweet_id}
        )
        
        return {
            "liked": result.get("data", {}).get("liked", False)
        }
    
    def retweet(self, tweet_id: str) -> dict:
        """Retweet a tweet"""
        # Get authenticated user ID
        user_result = self._make_request("users/me")
        user_id = user_result.get("data", {}).get("id")
        
        result = self._make_request(
            f"users/{user_id}/retweets",
            method="POST",
            json_data={"tweet_id": tweet_id}
        )
        
        return {
            "retweeted": result.get("data", {}).get("retweeted", False)
        }
    
    def get_user_metrics(self) -> dict:
        """Get user account metrics"""
        user_result = self._make_request(
            "users/me",
            params={"user.fields": "public_metrics,created_at,description"}
        )
        
        user_data = user_result.get("data", {})
        
        return {
            "followers_count": user_data.get("public_metrics", {}).get("followers_count", 0),
            "following_count": user_data.get("public_metrics", {}).get("following_count", 0),
            "tweet_count": user_data.get("public_metrics", {}).get("tweet_count", 0),
            "listed_count": user_data.get("public_metrics", {}).get("listed_count", 0),
            "created_at": user_data.get("created_at"),
            "description": user_data.get("description")
        }
    
    def search_tweets(self, query: str, max_results: int = 10,
                     since: str = None, until: str = None) -> list:
        """Search tweets"""
        params = {
            "query": query,
            "max_results": min(max_results, 100),
            "tweet.fields": "created_at,public_metrics,author_id,lang"
        }
        
        if since:
            params["start_time"] = since
        
        if until:
            params["end_time"] = until
        
        result = self._make_request(
            "tweets/search/recent",
            params=params
        )
        
        return result.get("data", [])
    
    def get_trends(self, woeid: int = 1) -> list:
        """Get trending topics (requires premium access)"""
        # Note: This requires elevated/premium access
        # Using recent search as fallback
        result = self._make_request(
            "tweets/search/recent",
            params={
                "query": "",
                "max_results": 10
            }
        )
        
        return result.get("data", [])


# Global Twitter client
twitter_client = None


def get_twitter_client() -> Optional[TwitterClient]:
    """Get or create Twitter client"""
    global twitter_client
    
    if twitter_client is None:
        api_key = os.getenv("TWITTER_API_KEY")
        api_secret = os.getenv("TWITTER_API_SECRET")
        access_token = os.getenv("TWITTER_ACCESS_TOKEN")
        access_token_secret = os.getenv("TWITTER_ACCESS_TOKEN_SECRET")
        bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
        
        if not all([api_key, api_secret, access_token, access_token_secret]):
            print("Missing Twitter credentials")
            return None
        
        twitter_client = TwitterClient(
            api_key, api_secret, 
            access_token, access_token_secret,
            bearer_token
        )
    
    return twitter_client


# ==================== MCP TOOL HANDLERS ====================

async def create_tweet_handler(arguments: dict) -> list:
    """Create tweet tool"""
    client = get_twitter_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Twitter"}')]
    
    try:
        result = client.create_tweet(
            text=arguments.get('text'),
            media_urls=arguments.get('media_urls'),
            reply_settings=arguments.get('reply_settings'),
            quote_tweet_id=arguments.get('quote_tweet_id')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def create_thread_handler(arguments: dict) -> list:
    """Create thread tool"""
    client = get_twitter_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Twitter"}')]
    
    try:
        result = client.create_thread(arguments.get('tweets', []))
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_tweets_handler(arguments: dict) -> list:
    """Get tweets tool"""
    client = get_twitter_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Twitter"}')]
    
    try:
        result = client.get_tweets(
            username=arguments.get('username'),
            max_results=arguments.get('max_results', 10),
            since=arguments.get('since'),
            until=arguments.get('until')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_mentions_handler(arguments: dict) -> list:
    """Get mentions tool"""
    client = get_twitter_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Twitter"}')]
    
    try:
        result = client.get_mentions(max_results=arguments.get('max_results', 10))
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def reply_to_tweet_handler(arguments: dict) -> list:
    """Reply to tweet tool"""
    client = get_twitter_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Twitter"}')]
    
    try:
        result = client.reply_to_tweet(
            tweet_id=arguments.get('tweet_id'),
            text=arguments.get('text')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_user_metrics_handler(arguments: dict) -> list:
    """Get user metrics tool"""
    client = get_twitter_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Twitter"}')]
    
    try:
        result = client.get_user_metrics()
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def search_tweets_handler(arguments: dict) -> list:
    """Search tweets tool"""
    client = get_twitter_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Twitter"}')]
    
    try:
        result = client.search_tweets(
            query=arguments.get('query'),
            max_results=arguments.get('max_results', 10),
            since=arguments.get('since'),
            until=arguments.get('until')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


def create_mcp_server():
    """Create MCP server with Twitter tools"""
    if not MCP_AVAILABLE:
        return None
    
    server = Server('twitter-mcp')
    
    @server.list_tools()
    async def list_tools():
        return [
            Tool(
                name='twitter_create_tweet',
                description='Create a new tweet',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'text': {'type': 'string', 'description': 'Tweet text (max 280 chars)'},
                        'media_urls': {'type': 'array', 'description': 'Image/video URLs'},
                        'reply_settings': {'type': 'string', 'description': 'everyone, following, mentionedUsers'},
                        'quote_tweet_id': {'type': 'string', 'description': 'Tweet ID to quote'}
                    },
                    'required': ['text']
                }
            ),
            Tool(
                name='twitter_create_thread',
                description='Create a thread of tweets',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'tweets': {
                            'type': 'array',
                            'description': 'Array of tweet objects with text field',
                            'items': {'type': 'object', 'properties': {'text': {'type': 'string'}}}
                        }
                    },
                    'required': ['tweets']
                }
            ),
            Tool(
                name='twitter_get_tweets',
                description='Get recent tweets',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'username': {'type': 'string', 'description': 'Twitter username'},
                        'max_results': {'type': 'integer', 'description': 'Max tweets (1-100)'},
                        'since': {'type': 'string', 'description': 'ISO date'},
                        'until': {'type': 'string', 'description': 'ISO date'}
                    }
                }
            ),
            Tool(
                name='twitter_get_mentions',
                description='Get mentions of authenticated user',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'max_results': {'type': 'integer', 'description': 'Max mentions (1-100)'}
                    }
                }
            ),
            Tool(
                name='twitter_reply_to_tweet',
                description='Reply to a tweet',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'tweet_id': {'type': 'string', 'description': 'Tweet ID to reply to'},
                        'text': {'type': 'string', 'description': 'Reply text'}
                    },
                    'required': ['tweet_id', 'text']
                }
            ),
            Tool(
                name='twitter_get_user_metrics',
                description='Get user account metrics',
                inputSchema={'type': 'object', 'properties': {}}
            ),
            Tool(
                name='twitter_search_tweets',
                description='Search tweets',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'query': {'type': 'string', 'description': 'Search query'},
                        'max_results': {'type': 'integer', 'description': 'Max results (1-100)'},
                        'since': {'type': 'string', 'description': 'ISO date'},
                        'until': {'type': 'string', 'description': 'ISO date'}
                    },
                    'required': ['query']
                }
            )
        ]
    
    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        handlers = {
            'twitter_create_tweet': create_tweet_handler,
            'twitter_create_thread': create_thread_handler,
            'twitter_get_tweets': get_tweets_handler,
            'twitter_get_mentions': get_mentions_handler,
            'twitter_reply_to_tweet': reply_to_tweet_handler,
            'twitter_get_user_metrics': get_user_metrics_handler,
            'twitter_search_tweets': search_tweets_handler
        }
        
        handler = handlers.get(name)
        if handler:
            return await handler(arguments)
        else:
            return [TextContent(type='text', text=f'Unknown tool: {name}')]
    
    return server


async def run_mcp_server():
    """Run the MCP server"""
    if not MCP_AVAILABLE:
        print("MCP SDK not available")
        return
    
    server = create_mcp_server()
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Twitter MCP Server')
    parser.add_argument('--test', action='store_true', help='Test connection')
    args = parser.parse_args()
    
    if args.test:
        print("Testing Twitter connection...")
        client = get_twitter_client()
        
        if client:
            try:
                # Get user metrics
                print("\n🐦 Account Information:")
                metrics = client.get_user_metrics()
                print(f"   Followers: {metrics.get('followers_count', 'N/A'):,}")
                print(f"   Following: {metrics.get('following_count', 'N/A'):,}")
                print(f"   Tweet Count: {metrics.get('tweet_count', 'N/A'):,}")
                print(f"   Listed: {metrics.get('listed_count', 'N/A'):,}")
                
                # Get recent tweets
                print("\n📝 Recent Tweets:")
                tweets = client.get_tweets(max_results=3)
                for i, tweet in enumerate(tweets, 1):
                    text = tweet.get('text', '')[:100]
                    print(f"   {i}. {text}...")
                    metrics = tweet.get('public_metrics', {})
                    print(f"      Retweets: {metrics.get('retweet_count', 0)}, Likes: {metrics.get('like_count', 0)}")
                
            except Exception as e:
                print(f"❌ Error: {e}")
        else:
            print("❌ Failed to connect to Twitter")
            print("\nSetup instructions:")
            print("1. Go to https://developer.twitter.com/")
            print("2. Apply for Developer Account")
            print("3. Create a Project and App")
            print("4. Get API Key, API Secret, Access Token, Access Token Secret")
            print("5. Set environment variables:")
            print("   export TWITTER_API_KEY=your_api_key")
            print("   export TWITTER_API_SECRET=your_api_secret")
            print("   export TWITTER_ACCESS_TOKEN=your_access_token")
            print("   export TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret")
    else:
        if MCP_AVAILABLE:
            import asyncio
            print("Starting Twitter MCP Server...")
            asyncio.run(run_mcp_server())
        else:
            print("MCP SDK not available. Run with --test to verify connection.")


if __name__ == '__main__':
    main()
