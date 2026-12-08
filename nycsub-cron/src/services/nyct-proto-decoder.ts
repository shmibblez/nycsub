import { BinaryReader } from "@bufbuild/protobuf/wire";

interface WithUnknownFields {
  _unknownFields?: { [key: number]: Uint8Array[] };
}

export function decodeNyct<T>(
  msg: WithUnknownFields | undefined,
  decoder: { decode: (input: Uint8Array) => T }
): T | undefined {
  const chunk = msg?._unknownFields?.[8010]?.[0];
  if (!chunk) return undefined;
  return decoder.decode(new BinaryReader(chunk).bytes());
}
