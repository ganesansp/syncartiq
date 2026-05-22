import { NextRequest, NextResponse } from 'next/server'

export async function POST(req: NextRequest) {
  const { username, password } = await req.json()

  if (
    username === process.env.GATE_USER &&
    password === process.env.GATE_PASS
  ) {
    const res = NextResponse.json({ ok: true })
    res.cookies.set('gate_session', process.env.GATE_PASS!, {
      httpOnly: true,
      secure: true,
      sameSite: 'lax',
      maxAge: 60 * 60 * 24 * 7,
      path: '/',
    })
    return res
  }

  return NextResponse.json({ error: 'Invalid credentials' }, { status: 401 })
}
