#!/usr/bin/env python3
"""
facebook_mcp_server.py - Facebook Page MCP Server

This MCP server provides Facebook Page integration for the AI Employee.
Post to Facebook Pages, get insights, and manage comments.

Uses Meta Graph API: https://developers.facebook.com/docs/graph-api

Usage:
    python3 facebook_mcp_server.py --test

Configuration:
    1. Create Facebook App at: https://developers.facebook.com/
    2. Get Page Access Token
    3. Add to .claude/mcp.json:
    {
      "mcpServers": {
        "facebook": {
          "command": "python3",
          "args": ["mcp_servers/integrations/facebook_mcp_server.py"],
          "env": {
            "FACEBOOK_PAGE_ID": "your_page_id",
            "FACEBOOK_ACCESS_TOKEN": "your_access_token"
          }
        }
      }
    }
"""

import os
import sys
import json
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


class FacebookClient:
    """Facebook Graph API Client"""
    
    GRAPH_VERSION = "v19.0"
    BASE_URL = f"https://graph.facebook.com/{GRAPH_VERSION}"
    
    def __init__(self, page_id: str, access_token: str):
        self.page_id = page_id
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
            elif method == "DELETE":
                response = self.session.delete(url, params=params, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                raise Exception(f"Facebook API Error: {result['error'].get('message', 'Unknown error')}")
            
            return result
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Connection error: {str(e)}")
    
    def get_page_info(self) -> dict:
        """Get page information"""
        return self._make_request(
            self.page_id,
            params={"fields": "id,name,username,category,followers_count,likes,about,website"}
        )
    
    def create_post(self, message: str, link: str = None, 
                   photo_url: str = None, video_url: str = None,
                   scheduled_time: str = None, published: bool = True) -> dict:
        """Create a post on the page"""
        data = {
            "message": message
        }
        
        if link:
            data["link"] = link
        
        if photo_url:
            data["photo_url"] = photo_url
        
        if video_url:
            data["video_url"] = video_url
        
        if scheduled_time and not published:
            data["scheduled_publish_time"] = scheduled_time
            data["published"] = False
        
        result = self._make_request(
            f"{self.page_id}/feed",
            method="POST",
            data=data
        )
        
        return {
            "id": result.get("id"),
            "post_id": result.get("id"),
            "status": "scheduled" if scheduled_time and not published else "published"
        }
    
    def get_posts(self, limit: int = 10, since: str = None, until: str = None) -> list:
        """Get page posts"""
        params = {
            "fields": "id,message,created_time,updated_time,likes.summary(true),comments.summary(true),shares,picture,full_picture",
            "limit": limit
        }
        
        if since:
            params["since"] = since
        
        if until:
            params["until"] = until
        
        result = self._make_request(
            f"{self.page_id}/feed",
            params=params
        )
        
        return result.get("data", [])
    
    def get_insights(self, metric_names: list = None, 
                    since: str = None, until: str = None) -> dict:
        """Get page insights/analytics"""
        if metric_names is None:
            metric_names = [
                "page_impressions_unique",
                "page_reach",
                "page_engaged_users",
                "page_post_engagements",
                "page_likes",
                "page_follows"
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
            f"{self.page_id}/insights",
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
    
    def get_comments(self, post_id: str, limit: int = 50) -> list:
        """Get comments on a post"""
        params = {
            "fields": "id,from,message,created_time,like_count,comment_count",
            "limit": limit,
            "order": "chronological"
        }
        
        result = self._make_request(
            f"{post_id}/comments",
            params=params
        )
        
        return result.get("data", [])
    
    def create_comment(self, post_id: str, message: str) -> dict:
        """Create comment on a post"""
        result = self._make_request(
            f"{post_id}/comments",
            method="POST",
            data={"message": message}
        )
        
        return {
            "id": result.get("id"),
            "status": "created"
        }
    
    def delete_post(self, post_id: str) -> bool:
        """Delete a post"""
        self._make_request(
            f"{post_id}",
            method="DELETE"
        )
        return True
    
    def search_posts(self, query: str, limit: int = 10) -> list:
        """Search posts by keyword"""
        posts = self.get_posts(limit=100)
        
        matching = []
        for post in posts:
            message = post.get("message", "")
            if query.lower() in message.lower():
                matching.append(post)
                if len(matching) >= limit:
                    break
        
        return matching


# Global Facebook client
fb_client = None


def get_facebook_client() -> Optional[FacebookClient]:
    """Get or create Facebook client"""
    global fb_client
    
    if fb_client is None:
        page_id = os.getenv("FACEBOOK_PAGE_ID")
        access_token = os.getenv("FACEBOOK_ACCESS_TOKEN")
        
        if not page_id or not access_token:
            print("Missing Facebook credentials")
            return None
        
        fb_client = FacebookClient(page_id, access_token)
    
    return fb_client


# ==================== MCP TOOL HANDLERS ====================

async def get_page_info_handler(arguments: dict) -> list:
    """Get page info tool"""
    client = get_facebook_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Facebook"}')]
    
    try:
        result = client.get_page_info()
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def create_post_handler(arguments: dict) -> list:
    """Create post tool"""
    client = get_facebook_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Facebook"}')]
    
    try:
        result = client.create_post(
            message=arguments.get('message'),
            link=arguments.get('link'),
            photo_url=arguments.get('photo_url'),
            video_url=arguments.get('video_url'),
            scheduled_time=arguments.get('scheduled_time'),
            published=arguments.get('published', True)
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_posts_handler(arguments: dict) -> list:
    """Get posts tool"""
    client = get_facebook_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Facebook"}')]
    
    try:
        result = client.get_posts(
            limit=arguments.get('limit', 10),
            since=arguments.get('since'),
            until=arguments.get('until')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_insights_handler(arguments: dict) -> list:
    """Get insights tool"""
    client = get_facebook_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Facebook"}')]
    
    try:
        result = client.get_insights(
            metric_names=arguments.get('metrics'),
            since=arguments.get('since'),
            until=arguments.get('until')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def create_comment_handler(arguments: dict) -> list:
    """Create comment tool"""
    client = get_facebook_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Facebook"}')]
    
    try:
        result = client.create_comment(
            post_id=arguments.get('post_id'),
            message=arguments.get('message')
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


async def get_comments_handler(arguments: dict) -> list:
    """Get comments tool"""
    client = get_facebook_client()
    
    if not client:
        return [TextContent(type='text', text='{"error": "Not connected to Facebook"}')]
    
    try:
        result = client.get_comments(
            post_id=arguments.get('post_id'),
            limit=arguments.get('limit', 50)
        )
        
        return [TextContent(type='text', text=json.dumps(result, indent=2))]
    except Exception as e:
        return [TextContent(type='text', text=json.dumps({"error": str(e)}, indent=2))]


def create_mcp_server():
    """Create MCP server with Facebook tools"""
    if not MCP_AVAILABLE:
        return None
    
    server = Server('facebook-mcp')
    
    @server.list_tools()
    async def list_tools():
        return [
            Tool(
                name='facebook_get_page_info',
                description='Get Facebook Page information',
                inputSchema={'type': 'object', 'properties': {}}
            ),
            Tool(
                name='facebook_create_post',
                description='Create a post on Facebook Page',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string', 'description': 'Post message'},
                        'link': {'type': 'string', 'description': 'Link to share'},
                        'photo_url': {'type': 'string', 'description': 'Photo URL'},
                        'video_url': {'type': 'string', 'description': 'Video URL'},
                        'scheduled_time': {'type': 'string', 'description': 'ISO format datetime for scheduling'},
                        'published': {'type': 'boolean', 'description': 'Publish immediately'}
                    },
                    'required': ['message']
                }
            ),
            Tool(
                name='facebook_get_posts',
                description='Get recent posts from Facebook Page',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'limit': {'type': 'integer', 'description': 'Number of posts'},
                        'since': {'type': 'string', 'description': 'ISO date'},
                        'until': {'type': 'string', 'description': 'ISO date'}
                    }
                }
            ),
            Tool(
                name='facebook_get_insights',
                description='Get Facebook Page insights/analytics',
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
                name='facebook_create_comment',
                description='Create comment on a Facebook post',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'post_id': {'type': 'string', 'description': 'Post ID'},
                        'message': {'type': 'string', 'description': 'Comment message'}
                    },
                    'required': ['post_id', 'message']
                }
            ),
            Tool(
                name='facebook_get_comments',
                description='Get comments on a Facebook post',
                inputSchema={
                    'type': 'object',
                    'properties': {
                        'post_id': {'type': 'string', 'description': 'Post ID'},
                        'limit': {'type': 'integer', 'description': 'Max comments'}
                    },
                    'required': ['post_id']
                }
            )
        ]
    
    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        handlers = {
            'facebook_get_page_info': get_page_info_handler,
            'facebook_create_post': create_post_handler,
            'facebook_get_posts': get_posts_handler,
            'facebook_get_insights': get_insights_handler,
            'facebook_create_comment': create_comment_handler,
            'facebook_get_comments': get_comments_handler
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
    
    parser = argparse.ArgumentParser(description='Facebook MCP Server')
    parser.add_argument('--test', action='store_true', help='Test connection')
    parser.add_argument('--page-id', help='Facebook Page ID')
    parser.add_argument('--access-token', help='Page Access Token')
    args = parser.parse_args()
    
    # Override env vars if provided
    if args.page_id:
        os.environ['FACEBOOK_PAGE_ID'] = args.page_id
    if args.access_token:
        os.environ['FACEBOOK_ACCESS_TOKEN'] = args.access_token
    
    if args.test:
        print("Testing Facebook connection...")
        client = get_facebook_client()
        
        if client:
            try:
                # Get page info
                print("\n📄 Page Information:")
                page_info = client.get_page_info()
                print(f"   Name: {page_info.get('name', 'N/A')}")
                print(f"   Followers: {page_info.get('followers_count', 'N/A'):,}")
                print(f"   Likes: {page_info.get('likes', 'N/A'):,}")
                print(f"   Category: {page_info.get('category', 'N/A')}")
                
                # Get recent posts
                print("\n📝 Recent Posts:")
                posts = client.get_posts(limit=3)
                for i, post in enumerate(posts, 1):
                    message = post.get('message', '')[:100]
                    print(f"   {i}. {message}...")
                    print(f"      Likes: {post.get('likes', {}).get('summary', {}).get('total_count', 0)}")
                
                # Get insights
                print("\n📊 Page Insights:")
                insights = client.get_insights()
                for metric, data in insights.items():
                    print(f"   {data['title']}: {data['value']:,}")
                
            except Exception as e:
                print(f"❌ Error: {e}")
        else:
            print("❌ Failed to connect to Facebook")
            print("\nSetup instructions:")
            print("1. Go to https://developers.facebook.com/")
            print("2. Create an App")
            print("3. Get Page Access Token with pages_manage_posts, pages_read_engagement")
            print("4. Set environment variables:")
            print("   export FACEBOOK_PAGE_ID=your_page_id")
            print("   export FACEBOOK_ACCESS_TOKEN=your_token")
    else:
        if MCP_AVAILABLE:
            import asyncio
            print("Starting Facebook MCP Server...")
            asyncio.run(run_mcp_server())
        else:
            print("MCP SDK not available. Run with --test to verify connection.")


if __name__ == '__main__':
    main()
