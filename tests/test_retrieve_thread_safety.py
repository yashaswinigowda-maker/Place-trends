import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from agents.tools import SRC_DIR

sys.path.insert(0, str(SRC_DIR))
import retrieve


class RetrieveThreadSafetyTest(unittest.TestCase):
    def test_collection_client_initializes_once_for_concurrent_requests(self):
        collection = object()
        client = Mock()
        client.list_collections.return_value = [SimpleNamespace(name=retrieve.COLLECTION_NAME)]
        client.get_collection.return_value = collection

        def create_client(path):
            time.sleep(0.03)
            return client

        with patch.object(retrieve, "_COLLECTION", None):
            with patch.object(retrieve.chromadb, "PersistentClient", side_effect=create_client) as factory:
                with ThreadPoolExecutor(max_workers=8) as executor:
                    results = list(executor.map(lambda _: retrieve.get_collection(), range(16)))

        self.assertEqual(factory.call_count, 1)
        self.assertTrue(all(result is collection for result in results))
