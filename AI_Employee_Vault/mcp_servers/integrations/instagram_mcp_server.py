#!/usr/bin/env python3
"""
instagram_mcp_server.py - Instagram Business MCP Server

This MCP server provides Instagram Business integration for the AI Employee.
Post to Instagram, get insights, and manage comments.

Uses Meta Graph API: https://developers.facebook.com/docs/instagram-api

Usage:
    python3 instagram_mcp_server.py --test

Configuration:
    1. Convert to Instagram Business Account
    2. Connect to Facebook Page
    3. Get Instagram Business Account ID
    4. Get Access Token with permissions
    5. Add to .claude/mcp.json
"""

import os
import sys
import json
import time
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


class InstagramClient:
    """Instagram Graph API Client"""
    
    GRAPH_VERSION = "v19.0"
    BASE_URL = f"https://graph.facebook.com/{GRAPH_VERSION}"
    
    def __init__(self, ig_account_id: str, access_token: str):
        self.ig_account_id = ig_account_id
        self.access_token = access_token
        self.session = requests.Session()
        
    def _make_request(self, endpoint: str, method: str = "GET", 
                     params: dict = None, data: dict = None) -> dict:
        """Make Graph API request"""
        url = f"{self.BASE_URL}/{endpoint}"
        
        if params is None:
            params = {}
        params["access_token"] = self.access_token
        
        try:
            if method == "GET":
                response = self.session.get(url, params=params, timeout=30)
            elif method == "POST":
                response = self.session.post(url, params=params, data=data, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                raise Exception(f"Instagram API Error: {result['error'].get('message', 'Unknown error')}")
            
            return result
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Connection error: {str(e)}")
    
    def get_account_info(self) -> dict:
        """Get Instagram Business account information"""
        return self._make_request(
            self.ig_account_id,
            params={"fields": "id,username,name,biography,website,followers_count,follows_count,media_count,profile_picture_url"}
        )
    
    def create_media_container(self, media_type: str, media_url: str = None,
                              image_url: str = None, caption: str = None,
                              is_carousel: bool = False, children: list = None) -> str:
        """Create a media container (first step to posting)"""
        data = {
            "image_url": image_url or media_url,
            "media_type": media_type
        }
        
        if caption:
            data["caption"] = caption
        
        if is_carousel and children:
            data["children"] = ",".join(children)
        
        result = self._make_request(
            f"{self.ig_account_id}/media",
            method="POST",
            data=data
        )
        
        return result.get("id")
    
    def publish_media(self, creation_id: str) -> dict:
        """Publish a media container (second step to posting)"""
        result = self._make_request(
            f"{self.ig_account_id}/media_publish",
            method="POST",
            data={"creation_id": creation_id}
        )
        
        return {
            "id": result.get("id"),
            "status": "published"
        }
    
    def create_post(self, image_url: str, caption: str = None,
                   is_video: bool = False, video_url: str = None) -> dict:
        """Create and publish an Instagram post (handles both steps)"""
        media_type = "VIDEO" if is_video else "IMAGE"
        url = video_url if is_video else image_url
        
        # Step 1: Create container
        creation_id = self.create_media_container(
            media_type=media_type,
            media_url=url,
            image_url=image_url if not is_video else None,
            caption=caption
        )
        
        # Wait a moment for processing
        time.sleep(2)
        
        # Step 2: Publish
        return self.publish_media(creation_id)
    
    def create_reel(self, video_url: str, caption: str = None,
                   cover_url: str = None, share_to_feed: bool = True) -> dict:
        """Create and publish an Instagram Reel"""
        data = {
            "video_url": video_url,
            "media_type": "REELS",
            "caption": caption
        }
        
        if cover_url:
            data["cover_url"] = cover_url
        
        if share_to_feed:
            data["share_to_feed"] = True
        
        # Step 1: Create container
        creation_id = self._make_request(
            f"{self.ig_account_id}/media",
            method="POST",
            data=data
        ).get("id")
        
        # Wait for processing
        time.sleep(3)
        
        # Step 2: Publish
        return self.publish_media(creation_id)
    
    def get_media(self, limit: int = 10) -> list:
        """Get account's media/posts"""
        result = self._make_request(
            f"{self.ig_account_id}/media",
            params={
                "fields": "id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count",
                "limit": limit
            }
        )
        
        return result.get("data", [])
    
    def get_insights(self, metric_names: list = None,
                    since: str = None, until: str = None) -> dict:
        """Get account insights/analytics"""
        if metric_names is None:
            metric_names = [
                "impressions",
                "reach",
                "profile_views",
                "follower_count",
                "email_contacts",
                "phone_call_clicks",
                "text_message_clicks",
                "get_directions_clicks",
                "website_clicks"
            ]
        
        params = {
            "metric": ",".join(metric_names),
            "period": "day"
        }
        
        if since:
            params["since"] = since
        
        if until:
            params["until"] = until
        
        result = self._make_request(
            f"{self.ig_account_id}/insights",
            params=params
        )
        
        # Format insights
        insights = {}
        for metric in result.get("data", []):
            name = metric["name"]
            values = metric.get("values", [])
            insights[name] = {
                "value": values[-1]["value"] if values else 0,
                "period": metric.get("period", "day"),
                "title": metric.get("title", name)
            }
        
        return insights
    
    def get_comments(self, media_id: str, limit: int = 50) -> list:
        """Get comments on a media post"""
        result = self._make_request(
            f"{media_id}/comments",
            params={
                "fields": "id,from,username,text,timestamp,like_count",
                "limit": limit
            }
        )
        
        return result.get("data", [])
    
    def create_comment(self, media_id: str, text: str) -> dict:
        """Create comment on a media post"""
        result = self._make_request(
            f"{media_id}/comments",
            method="POST",
            data={"text": text}
        )
        
        return {
            "id": result.get("id"),
            "status": "created"
        }
    
    def reply_to_comment(self, comment_id: str, text: str) -> dict:
        """Reply to a comment"""
        result = self._make_request(
            f"{comment_id}/comments",
            method="POST",
            data={"text": text}
        )
        
        return {
            "id": result.get("id"),
            "status": "created"
        }
    
    def hide_comment(self, comment_id: str) -> bool:
        """Hide a comment (spam/inappropriate)"""
        self._make_request(
            f"{comment_id}/hide_comment",
            method="POST",
            data={"hide": True}
        )
        return True
    
    def get_hashtag_info(self, hashtag: str) -> dict:
        """Get information about a hashtag"""
        result = self._make_request(
            f"{self.ig_account_id}/hashtags",
            params={
                "q": hashtag,
                "fields": "id,name,media_count"
            }
        )
        
        hashtags = result.get("data", [])
        return hashtags[0] if hashtags else {}
    
    def get_top_hashtags(self) -> list:
        """Get top performing hashtags for the account"""
        result = self._make_request(
            f"{self.ig_account_id}/top_hashtags",
            params={"fields": "id,name,media_count"}
        )
        
        return result.get("data", [])[:10]


# Global Instagram client
ig_client = None


def get_instagram_client() -> Optional[InstagramClient]:
    """Get or create Instagram client"""
    global ig_client
    
    if ig_client is None:
        ig_account_id = os.getenv("INSTAGRAM_ACCOUNT_ID")
        access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
        
        if not ig_account_id or not access_token:
            print("Missing Instagram credentials")
            return None
        
        ig_client = InstagramClient(ig_account_id, access_token)
    
    return ig_client


# ==================== MCP TOOL HANDLERS ====================

async def get_account_info_handler(arguments: dict) -> list:
    """Get account info tool"""
    client = get_instagram_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Instagram"}')]
    
    try:
        result = client.get_account_info()
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def create_post_handler(arguments: dict) -> list:
    """Create post tool"""
    client = get_instagram_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Instagram"}')]
    
    try:
        result = client.create_post(
            image_url=arguments.get('image_url'),
            caption=arguments.get('caption'),
            is_video=arguments.get('is_video', False),
            video_url=arguments.get('video_url')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def create_reel_handler(arguments: dict) -> list:
    """Create reel tool"""
    client = get_instagram_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Instagram"}')]
    
    try:
        result = client.create_reel(
            video_url=arguments.get('video_url'),
            caption=arguments.get('caption'),
            cover_url=arguments.get('cover_url'),
            share_to_feed=arguments.get('share_to_feed', True)
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_media_handler(arguments: dict) -> list:
    """Get media tool"""
    client = get_instagram_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Instagram"}')]
    
    try:
        result = client.get_media(limit=arguments.get('limit', 10))
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_insights_handler(arguments: dict) -> list:
    """Get insights tool"""
    client = get_instagram_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Instagram"}')]
    
    try:
        result = client.get_insights(
            metric_names=arguments.get('metrics'),
            since=arguments.get('since'),
            until=arguments.get('until')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_comments_handler(arguments: dict) -> list:
    """Get comments tool"""
    client = get_instagram_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Instagram"}')]
    
    try:
        result = client.get_comments(
            media_id=arguments.get('media_id'),
            limit=arguments.get('limit', 50)
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def create_comment_handler(arguments: dict) -> list:
    """Create comment tool"""
    client = get_instagram_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Instagram"}')]
    
    try:
        result = client.create_comment(
            media_id=arguments.get('media_id'),
            text=arguments.get('text')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


def create_mcp_server():
    """Create MCP server with Instagram tools"""
    if not MCP_AVAILABLE:
        return None
    
    server = Server('instagram-mcp')
    
    @server.list_tools()
    async def list_tools():
        return [
            Tool(
                name='instagram_get_account_info',
                description='Get Instagram Business account information',
                inputSchema={'type': 'object', 'properties': {}}
            ),
            Tool(
                name='instagram_create_post',
                description='Create and publish an Instagram post',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'image_url': {'type': 'string', 'description': 'Image URL'},
                        'caption': {'type': 'string', 'description': 'Post caption'},
                        'is_video': {'type': 'boolean', 'description': 'Is this a video'},
                        'video_url': {'type': 'string', 'description': 'Video URL'}
                    },
                    'required': ['image_url']
                }
            ),
            Tool(
                name='instagram_create_reel',
                description='Create and publish an Instagram Reel',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'video_url': {'type': 'string', 'description': 'Video URL'},
                        'caption': {'type': 'string', 'description': 'Reel caption'},
                        'cover_url': {'type': 'string', 'description': 'Cover image URL'},
                        'share_to_feed': {'type': 'boolean', 'description': 'Share to feed'}
                    },
                    'required': ['video_url']
                }
            ),
            Tool(
                name='instagram_get_media',
                description='Get recent Instagram posts',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'limit': {'type': 'integer', 'description': 'Number of posts'}
                    }
                }
            ),
            Tool(
                name='instagram_get_insights',
                description='Get Instagram account insights',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'metrics': {'type': 'array', 'description': 'Metric names'},
                        'since': {'type': 'string', 'description': 'ISO date'},
                        'until': {'type': 'string', 'description': 'ISO date'}
                    }
                }
            ),
            Tool(
                name='instagram_get_comments',
                description='Get comments on an Instagram post',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'media_id': {'type': 'string', 'description': 'Media ID'},
                        'limit': {'type': 'integer', 'description': 'Max comments'}
                    },
                    'required': ['media_id']
                }
            ),
            Tool(
                name='instagram_create_comment',
                description='Create comment on an Instagram post',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'media_id': {'type': 'string', 'description': 'Media ID'},
                        'text': {'type': 'string', 'description': 'Comment text'}
                    },
                    'required': ['media_id', 'text']
                }
            )
        ]
    
    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        handlers = {
            'instagram_get_account_info': get_account_info_handler,
            'instagram_create_post': create_post_handler,
            'instagram_create_reel': create_reel_handler,
            'instagram_get_media': get_media_handler,
            'instagram_get_insights': get_insights_handler,
            'instagram_get_comments': get_comments_handler,
            'instagram_create_comment': create_comment_handler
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
    
    parser = argparse.ArgumentParser(description='Instagram MCP Server')
    parser.add_argument('--test', action='store_true', help='Test connection')
    args = parser.parse_args()
    
    if args.test:
        print("Testing Instagram connection...")
        client = get_instagram_client()
        
        if client:
            try:
                # Get account info
                print("\n📷 Account Information:")
                account = client.get_account_info()
                print(f"   Username: @{account.get('username', 'N/A')}")
                print(f"   Name: {account.get('name', 'N/A')}")
                print(f"   Followers: {account.get('followers_count', 'N/A'):,}")
                print(f"   Following: {account.get('follows_count', 'N/A'):,}")
                print(f"   Posts: {account.get('media_count', 'N/A')}")
                
                # Get recent media
                print("\n📸 Recent Posts:")
                media = client.get_media(limit=3)
                for i, post in enumerate(media, 1):
                    caption = post.get('caption', '')[:50]
                    print(f"   {i}. {caption}...")
                    print(f"      Likes: {post.get('like_count', 0)}, Comments: {post.get('comments_count', 0)}")
                
                # Get insights
                print("\n📊 Account Insights:")
                insights = client.get_insights()
                for metric, data in insights.items():
                    print(f"   {data['title']}: {data['value']:,}")
                
            except Exception as e:
                print(f"❌ Error: {e}")
        else:
            print("❌ Failed to connect to Instagram")
            print("\nSetup instructions:")
            print("1. Convert to Instagram Business account")
            print("2. Connect to Facebook Page")
            print("3. Get Instagram Business Account ID from Graph API")
            print("4. Get Access Token with instagram_basic, instagram_content_publish, pages_read_engagement")
            print("5. Set environment variables:")
            print("   export INSTAGRAM_ACCOUNT_ID=your_ig_account_id")
            print("   export INSTAGRAM_ACCESS_TOKEN=your_token")
    else:
        if MCP_AVAILABLE:
            import asyncio
            print("Starting Instagram MCP Server...")
            asyncio.run(run_mcp_server())
        else:
            print("MCP SDK not available. Run with --test to verify connection.")


if __name__ == '__main__':
    main()
