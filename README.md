# hpack

HPACK, the way in which HTTP/2 makes headers small, after RFC 7541, for Foundation programs. It is written in Foundation
alone and suits those who write clients and servers.

- `NewEncoder` makes an `Encoder`, whose `Write` turns fields into a block. `Resize` sets the size of its table, as far as the
  other side allows.
- `NewDecoder` makes a `Decoder`, whose `Read` turns a block back into fields. It never gives more than the limit it is given.
  `Allow` sets how large the table of the other side may be.
- `Text` makes a `Field` out of texts. With `IsSecret` nobody on the way keeps the value.

There is one encoder and one decoder for each connection, and all blocks go through them in their order. Values that change
with every request, such as paths, stay out of the table.

## Use

```
dependency hpack ^0.1.0 registry foundation
dependency vec ^0.1.3 registry foundation
```

```foundation
import hpack
import vec

fn main() i32 {
    var fields = vec.New<hpack.Field>()
    fields.Push(hpack.Text(":method", "GET"))
    fields.Push(hpack.Text(":path", "/"))
    var encoder = hpack.NewEncoder()
    var decoder = hpack.NewDecoder(4096)
    const block = encoder.Write(fields)
    const got = decoder.Read(block, 65536) else reason {
        print(reason)
        return 1
    }
    print("fields: " + block.Hex())
    if got.Len() != 2 return 1
    0
}
```

The tests read blocks of other programs from [hpack-test-case](https://github.com/http2jp/hpack-test-case), which `gen/main.py`
picks out.

## License

MIT OR Apache-2.0.
