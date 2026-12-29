"""Read-only OPC UA adapter for the host report exporter.

Node strings are the configured prefix followed by the PLC variable path.
Only missing optional nodes are defaulted by the caller; connection and
authorization errors propagate.
"""
import asyncio


class OpcUaClient:
    def __init__(self, url, namespace=4, node_prefix="", user=None, password=None):
        self.url = url
        self.namespace = namespace
        self.node_prefix = node_prefix
        self.user = user
        self.password = password

    def node_id(self, expression):
        return "ns=%d;s=%s%s" % (self.namespace, self.node_prefix, expression)

    def read_vars(self, expressions):
        try:
            from asyncua import Client
        except ImportError:
            try:
                from opcua import Client
            except ImportError as exc:
                raise RuntimeError("Install asyncua or opcua for the OPC UA backend") from exc
            return self._read_legacy(Client, expressions)
        return asyncio.run(self._read_async(Client, expressions))

    async def _read_async(self, client_type, expressions):
        client = client_type(self.url)
        if self.user is not None:
            client.set_user(self.user)
            client.set_password(self.password or "")
        result = {}
        async with client:
            for expression in expressions:
                try:
                    # asyncua 3 requires explicit string parsing, while older
                    # releases also accept a string in get_node.
                    get_node = getattr(client, "get_node_from_string", client.get_node)
                    result[expression] = await get_node(self.node_id(expression)).read_value()
                except Exception as exc:
                    if not _missing_node(exc):
                        raise
        return result

    def _read_legacy(self, client_type, expressions):
        client = client_type(self.url)
        if self.user is not None:
            client.set_user(self.user)
            client.set_password(self.password or "")
        client.connect()
        try:
            result = {}
            for expression in expressions:
                try:
                    result[expression] = client.get_node(self.node_id(expression)).get_value()
                except Exception as exc:
                    if not _missing_node(exc):
                        raise
            return result
        finally:
            client.disconnect()


def _missing_node(exc):
    # Match the OPC UA status name, not arbitrary transport or security errors.
    return type(exc).__name__ in ("BadNodeIdUnknown", "BadNodeIdInvalid")
