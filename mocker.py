#!/usr/bin/env python3
"""JSON API Mocker - Instant REST API from a JSON file"""

import argparse
import json
import sys
import time
from pathlib import Path

try:
    from flask import Flask, jsonify, request, abort
except ImportError:
    print("Install Flask: pip install flask")
    sys.exit(1)

app = Flask(__name__)
DATA = {}
DATA_FILE = None
DELAY = 0
READONLY = False


def save_data():
    if DATA_FILE and not READONLY:
        with open(DATA_FILE, 'w') as f:
            json.dump(DATA, f, indent=2)


def next_id(collection):
    items = DATA.get(collection, [])
    if not items:
        return 1
    return max(item.get('id', 0) for item in items) + 1


def filter_items(items, args):
    """Apply query parameter filters"""
    filtered = items[:]
    
    # Full-text search
    q = args.get('q')
    if q:
        q = q.lower()
        filtered = [i for i in filtered if q in json.dumps(i).lower()]
    
    # Field filters
    for key, val in args.items():
        if key.startswith('_') or key == 'q':
            continue
        filtered = [i for i in filtered if str(i.get(key, '')) == val]
    
    # Sorting
    sort_field = args.get('_sort')
    if sort_field:
        order = args.get('_order', 'asc')
        filtered.sort(key=lambda x: x.get(sort_field, ''), reverse=(order == 'desc'))
    
    # Pagination
    page = args.get('_page', type=int)
    limit = args.get('_limit', type=int)
    if page and limit:
        start = (page - 1) * limit
        filtered = filtered[start:start + limit]
    elif limit:
        filtered = filtered[:limit]
    
    return filtered


@app.after_request
def add_cors(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    return response


@app.before_request
def add_delay():
    if DELAY > 0:
        time.sleep(DELAY / 1000)


def register_routes(collection):
    def get_all():
        items = DATA.get(collection, [])
        return jsonify(filter_items(items, request.args))
    
    def get_one(item_id):
        items = DATA.get(collection, [])
        item = next((i for i in items if i.get('id') == item_id), None)
        if not item:
            abort(404)
        return jsonify(item)
    
    def create():
        if READONLY:
            abort(405)
        item = request.get_json()
        if not item:
            abort(400)
        item['id'] = next_id(collection)
        DATA.setdefault(collection, []).append(item)
        save_data()
        return jsonify(item), 201
    
    def update(item_id):
        if READONLY:
            abort(405)
        items = DATA.get(collection, [])
        idx = next((i for i, x in enumerate(items) if x.get('id') == item_id), None)
        if idx is None:
            abort(404)
        updates = request.get_json()
        if updates:
            items[idx].update(updates)
            items[idx]['id'] = item_id
            save_data()
        return jsonify(items[idx])
    
    def delete(item_id):
        if READONLY:
            abort(405)
        items = DATA.get(collection, [])
        DATA[collection] = [i for i in items if i.get('id') != item_id]
        save_data()
        return '', 204
    
    prefix = f'/{collection}'
    app.add_url_rule(prefix, f'{collection}_list', get_all, methods=['GET'])
    app.add_url_rule(prefix, f'{collection}_create', create, methods=['POST'])
    app.add_url_rule(f'{prefix}/<int:item_id>', f'{collection}_get', get_one, methods=['GET'])
    app.add_url_rule(f'{prefix}/<int:item_id>', f'{collection}_update', update, methods=['PUT'])
    app.add_url_rule(f'{prefix}/<int:item_id>', f'{collection}_delete', delete, methods=['DELETE'])


def main():
    global DATA, DATA_FILE, DELAY, READONLY
    
    parser = argparse.ArgumentParser(description='JSON API Mocker')
    parser.add_argument('--data', required=True, help='Path to JSON data file')
    parser.add_argument('--port', type=int, default=3000)
    parser.add_argument('--delay', type=int, default=0, help='Response delay in ms')
    parser.add_argument('--readonly', action='store_true')
    parser.add_argument('--host', default='127.0.0.1')
    args = parser.parse_args()
    
    DATA_FILE = args.data
    DELAY = args.delay
    READONLY = args.readonly
    
    with open(DATA_FILE) as f:
        DATA.update(json.load(f))
    
    for collection in DATA:
        if isinstance(DATA[collection], list):
            register_routes(collection)
            print(f'  /{collection} ({len(DATA[collection])} items)')
    
    print(f'\nMock API running at http://{args.host}:{args.port}')
    if DELAY:
        print(f'Response delay: {DELAY}ms')
    if READONLY:
        print('Read-only mode: POST/PUT/DELETE disabled')
    
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == '__main__':
    main()
